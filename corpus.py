"""Untimed acquisition and independent stdlib WAV oracle. Run outside the checkout."""
from pathlib import Path
import hashlib, subprocess, sys, tarfile, wave

FSDD = '26eb9aaf76e81b692f806f9140c2d2777410d7a1'
F_ARCHIVE = '9a68686ad29274bd0affde81b244953e677c9d7048dfb8acaf1168d7758bafab'
L_ARCHIVE = '76f87d090650617fca0cac8f88b9416e0ebf80350acb97b343a85fa903728ab3'
digits = Path(f'free-spoken-digit-dataset-{FSDD}/recordings')
books = Path('LibriSpeech/dev-clean')
index = []
unique = set()


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def fetch(file, url, digest, folder):
    path = Path(file)
    if not path.exists():
        subprocess.run(['curl', '-fLSs', '--retry', '2', url, '-o', file+'.part'], check=True)
        Path(file+'.part').rename(path)
    if sha(path) != digest:
        raise ValueError(f'Archive mismatch: {file}')
    if not folder.exists():
        with tarfile.open(path) as src:
            src.extractall(filter='data')


def decode(path):
    with wave.open(str(path)) as w:
        meta = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        data = w.readframes(meta[-1])
        assert len(data) == meta[1]*meta[2]*meta[3]
        return meta, data


def batch(name, sources, trims=False, extended=False):
    rows, offsets, playlist = [], [], []
    pos = 0
    with Path(name+'.pcm').open('wb') as raw:
        for i, src in enumerate(sources):
            path = src
            if src.suffix == '.flac':
                path = Path('speech') / (src.stem + (' reading.wav' if trims else '.wav'))
                if extended:
                    cmd = ['flac', '-sdf', '--force-extensible-wave-format', '-o', path, src]
                else:
                    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src]
                    if trims:
                        transcript = next(src.parent.glob('*.trans.txt')).read_text()
                        text = dict(line.split(' ',1) for line in transcript.splitlines())[src.stem]
                        cmd.extend(['-metadata','comment='+text])
                    cmd.extend(['-c:a', 'pcm_s16le', path])
                subprocess.run(cmd, check=True)
            (rate, channels, width, count), data = decode(path)
            if name == 'studio':
                assert (rate, channels, width) == (48000, 1, 3)
            else:
                assert (rate, channels, width) == (8000 if src==path else 16000, 1, 2)
            if src != path:
                original = subprocess.check_output(['flac','-sdc','--force-raw-format',
                                                    '--endian=little','--sign=signed', src])
                assert original == data
            digest = hashlib.sha256(data).hexdigest()
            assert digest not in unique
            unique.add(digest)
            start, end = (i+1, count-i-3) if trims else (0, count)
            if trims and i == 0:
                end = start+1
            raw.write(data[start*width:end*width])
            rows.append(f'{path}\t{start}\t{end}\n' if trims else f'{path}\n')
            offsets.append(f'{path}\t{start}\t{end}\t{pos}\t{pos+end-start}\t{rate}\n')
            playlist.append(f"file '{path}'\n")
            index.append(f'{name}\t{src}\t{sha(src)}\t{sha(path)}\t{digest}\t{count}\n')
            pos += end-start
    Path(name+'.tsv').write_text(''.join(rows), newline='\r\n' if trims else '\n')
    Path(name+'.map').write_text('path\tsource_start\tsource_end\toutput_start\toutput_end\trate_hz\n'+''.join(offsets))
    if not trims:
        Path(name+'.ffconcat').write_text(''.join(playlist))
    print(name, len(rows), rate, pos, pos/rate, pos*width, flush=True)


def prepare(short):
    fetch('fsdd.tar.gz', 'https://codeload.github.com/Jakobovski/free-spoken-digit-dataset/tar.gz/'+FSDD,
          F_ARCHIVE, digits)
    files = [digits / f'{d}_{speaker}_{i}.wav' for i in range(10)
             for speaker in ('george','jackson','lucas','nicolas','theo','yweweler') for d in range(10)]
    batch('digits40', files[:40])
    batch('digits400', files[40:440])
    batch('cuts', files[440:445], trims=True)
    # A different real take for the first digit, for the replacement check.
    replacement = digits/'0_george_11.wav'
    (rate, _, _, frames), data = decode(replacement)
    assert rate == 8000 and hashlib.sha256(data).hexdigest() not in unique
    index.append(f'retake\t{replacement}\t{sha(replacement)}\t{sha(replacement)}\t{hashlib.sha256(data).hexdigest()}\t{frames}\n')
    Path('retake.tsv').write_text(Path('digits40.tsv').read_text().replace(str(files[0]),str(replacement)))
    with open('retake.pcm','wb') as raw, open('retake.map','w') as offsets:
        offsets.write(Path('digits40.map').read_text().splitlines(keepends=True)[0])
        pos = 0
        for path in Path('retake.tsv').read_text().splitlines():
            (_, _, _, n), data = decode(Path(path))
            raw.write(data)
            offsets.write(f'{path}\t0\t{n}\t{pos}\t{pos+n}\t{rate}\n')
            pos += n
    if not short:
        fetch('dev-clean.tar.gz', 'https://www.openslr.org/resources/12/dev-clean.tar.gz', L_ARCHIVE, books)
        ordered = sorted(books.glob('*/*/*.flac'),key=lambda p: tuple(map(int,p.stem.split('-'))))
        Path('speech').mkdir(exist_ok=True)
        batch('book12', ordered[:12])
        batch('book120', ordered[12:132])
        batch('extended', ordered[132:135], extended=True)
        batch('passages', ordered[135:138], trims=True)
        Path('mixed.tsv').write_text(f'{files[0]}\n'+Path('book12.tsv').read_text().splitlines()[0]+'\n')
        Path('compressed.tsv').write_text(f'{ordered[0]}\n')
    Path('sources.tsv').write_text('batch\tsource\tsource_sha256\twav_sha256\tpcm_sha256\tframes\n'+''.join(index))


def check():
    for name in ['digits40','digits400','book12','book120','cuts','passages','extended','retake']:
        rate = 8000 if name.startswith('digits') or name in ('cuts','retake') else 16000
        if name=='retake':
            raw = b''.join(decode(Path(p))[1] for p in Path('retake.tsv').read_text().splitlines())
        else:
            raw = Path(name+'.pcm').read_bytes()
        for tool in (['wavejoin','ffmpeg','sox'] if name.startswith(('digits','book')) else ['wavejoin']):
            path = Path(name+'.'+tool+'.wav')
            meta, data = decode(path)
            assert meta == (rate,1,2,len(raw)//2) and data==raw, path
            print(path, meta, 'OK')


def studio(bin_path):
    # Use only complete original archive members. Bound transfer on this 7.95 GB archive.
    prefix = Path('basque.part')
    url = 'https://zenodo.org/api/records/17952596/files/hitz_aholab_eu_antton.tar.gz/content'
    if not prefix.exists():
        subprocess.run(['curl', '-fsSL', '--range', '0-8388607', '--max-filesize', '8388608',
                        url, '-o', 'basque.download'], check=True)
        Path('basque.download').rename(prefix)
    assert sha(prefix) == 'e0aac41d33ffc6280ffa0d00a6120062a7a4bf4eb5c705f821e4ad4c691e1422'
    sources = []
    with tarfile.open(prefix, 'r|gz') as archive:
        for member in archive:
            if member.isfile() and member.name.endswith('.wav'):
                path = Path('studio') / Path(member.name).name
                path.parent.mkdir(exist_ok=True)
                data = archive.extractfile(member).read()
                assert len(data) == member.size
                path.write_bytes(data)
                sources.append(path)
                if len(sources) == 3:
                    break
    assert len(sources) == 3
    batch('studio',sources)
    Path('studio-sources.tsv').write_text('batch\tsource\tsource_sha256\twav_sha256\tpcm_sha256\tframes\n'+''.join(index))
    raw = Path('studio.pcm').read_bytes()
    assert len(raw)%2 == 1
    subprocess.run([bin_path, 'wav', 'studio.tsv', 'assembled.wav', 'assembled.map'],check=True)
    subprocess.run([bin_path, 'pcm', 'studio.tsv', 'assembled.pcm'],check=True)
    assert Path('assembled.pcm').read_bytes() == raw
    assert Path('assembled.map').read_bytes() == Path('studio.map').read_bytes()
    meta, data = decode(Path('assembled.wav'))
    assert data == raw and meta == (48000,1,3,len(raw)//3)
    b = Path('assembled.wav').read_bytes()
    assert len(b)==len(raw)+45 and b[-1]==0
    assert int.from_bytes(b[4:8],'little')+8==len(b)
    assert int.from_bytes(b[40:44],'little')==len(raw)
    print('24-bit WAV, raw, offsets, RIFF length, data length and odd pad OK')


if __name__ == '__main__':
    if sys.flags.optimize:
        raise SystemExit('Requires assertions')
    if sys.argv[1] == 'studio':
        studio(sys.argv[2])
    elif sys.argv[1] == 'check':
        check()
    elif sys.argv[1] in ('prepare','digits'):
        prepare(sys.argv[1]=='digits')
    else:
        raise SystemExit('use prepare, digits, check or studio BINARY')
