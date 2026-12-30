"""Prepare authentic edge cases and independently verify outputs. Run outside the project."""
from pathlib import Path
import hashlib
import subprocess
import sys
import wave
from corpus import decode, sha

# Official HCRC dialogue directory. CC BY 4.0.
DIALOGUES = {
    'q1ec1.mix.wav':'189fe0041c36bd880b0af507bde5ed649206ceed7c8132d1e926adb7b27d1e98',
    'q1ec2.mix.wav':'85d38b8b13615ab2a0c9fd204ebce745e8b8a72cdb2b6dd3b9d8adb860fe044c',
}
DAMAGED = {'q6ec2.mix.wav':'3e1557c670a72117c75eaf20f97ae4a221a8c89c60a80bde2e453999951271e7'}
ROOT = 'https://groups.inf.ed.ac.uk/maptask/signals/dialogues/'
ledger = ['case\tfile\tsource_sha256\twav_sha256\tframes\tchannels\tbits\trate\n']


def convert(src, path, codec):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',src,'-c:a',codec,path],check=True)


def group(name, items):
    rows, offsets = [], ['path\tsource_start\tsource_end\toutput_start\toutput_end\trate_hz\n']
    pos = 0
    with open(name+'.pcm','wb') as out:
        for i,(src, path) in enumerate(items):
            source_sha = sha(src)
            if name=='stereo':
                assert source_sha==DIALOGUES[path.name]
            else:
                if name=='eight':
                    _, data = decode(src)
                    assert not any(data[::2])
                    convert(src, path, 'pcm_u8')
                else:
                    convert(src, path, 'pcm_s32le')
            (rate,ch,width,count), pcm = decode(path)
            assert (rate,ch,width)==dict(stereo=(20000,2,2),eight=(8000,1,1),
                                        wide=(16000,1,4))[name]
            if name == 'stereo':
                assert pcm[::4]!=pcm[2::4], 'expected different left and right channels'
            else:
                original = decode(src)[1] if name=='eight' else subprocess.check_output(
                    ['flac','-sdc','--force-raw-format','--endian=little','--sign=signed',src])
                restored=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',path,
                                                  '-f','s16le','-'])
                assert original==restored
            # Ranges are in frames, including for two-channel files.
            start, end = i+1,count-3-i
            rows.append(f'{path}\t{start}\t{end}\n')
            offsets.append(f'{path}\t{start}\t{end}\t{pos}\t{pos+end-start}\t{rate}\n')
            pos+=end-start
            out.write(pcm[start*ch*width:end*ch*width])
            ledger.append(f'{name}\t{path}\t{source_sha}\t{sha(path)}\t{count}\t{ch}\t{width*8}\t{rate}\n')
    Path(name+'.tsv').write_text(''.join(rows))
    Path(name+'.map').write_text(''.join(offsets))
    print(name, pos, 'frames')


def prepare(root):
    for file, digest in (DIALOGUES | DAMAGED).items():
        if not Path(file).exists():
            subprocess.run(['curl','-fsSL','--retry','2',ROOT+file,'-o',file],check=True)
        assert sha(Path(file))==digest
    broken=Path('q6ec2.mix.wav')
    assert broken.stat().st_size==7684096
    with broken.open('rb') as src:
        assert int.from_bytes(src.read(8)[4:],'little')+8==65334896
    Path('truncated.tsv').write_text('q1ec1.mix.wav\nq6ec2.mix.wav\n')
    group('stereo',[(Path(f),Path(f)) for f in DIALOGUES])
    # Use additional distinct FSDD takes from the pinned archive.
    fsdd = next(root.glob('free-spoken-digit-dataset-*/recordings'))
    takes = [fsdd/f'0_nicolas_{i}.wav' for i in [40,41,42]]
    group('eight', [(p,Path(p.name)) for p in takes])
    books = sorted((root/'LibriSpeech/dev-clean').glob('*/*/*.flac'),
                   key=lambda p: tuple(map(int,p.stem.split('-'))))[138:141]
    group('wide', [(p,Path(p.stem+'.wav')) for p in books])
    h=sha(broken)
    ledger.append(f'truncated\t{broken}\t{h}\t{h}\tunknown\t2\t16\t20000\n')
    Path('edge-sources.tsv').write_text(''.join(ledger))


def check():
    for name, rate, channels, width in [('stereo',20000,2,2),('eight',8000,1,1),('wide',16000,1,4)]:
        path = Path(name+'.wavejoin.wav')
        meta,pcm=decode(path)
        raw=Path(name+'.pcm').read_bytes()
        assert pcm==raw and meta==(rate,channels,width,len(raw)//channels//width)
        assert path.stat().st_size==44+len(raw)+len(raw)%2
        print(name,meta,hashlib.sha256(raw).hexdigest(),'OK')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Requires assertions')
    if sys.argv[1]=='prepare':
        prepare(Path(sys.argv[2]).absolute())
    elif sys.argv[1]=='check':
        check()
    else:
        raise SystemExit('use prepare CORPUS or check')
