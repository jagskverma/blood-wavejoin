"""Real RIFF boundary test. Run in its own scratch directory, outside the checkout."""
from itertools import groupby
from pathlib import Path
import hashlib
import subprocess
import sys
import tarfile
import wave
from corpus import sha

URL='https://openslr.trmal.net/resources/12/train-clean-100.tar.gz'
PREFIX='0943828a3688797241b6a03ef2337fe85563339c29046ccbfda1d9d0f7450f0c'
CHUNK=64*1024*1024
LIMIT=(2**32-1-36)//4


def prepare():
    parts=[Path(f'{i:02d}.part') for i in range(22)]
    digest=hashlib.sha256()
    for i,path in enumerate(parts):
        if not path.exists():
            subprocess.run(['curl','-fsSL','--retry','2','--range',f'{i*CHUNK}-{(i+1)*CHUNK-1}',
                            '--max-filesize',str(CHUNK),URL,'-o','fetch.tmp'],check=True)
            Path('fetch.tmp').rename(path)
        assert path.stat().st_size==CHUNK
        digest.update(path.read_bytes())
    assert digest.hexdigest()==PREFIX
    Path('utterances').mkdir(exist_ok=True)
    files=[]
    duration=0
    # Stop after 19 hours of complete FLAC members. tarfile reads gzip incrementally.
    with subprocess.Popen(['cat',*parts],stdout=subprocess.PIPE) as stream:
        with tarfile.open(fileobj=stream.stdout,mode='r|gz') as archive:
            for entry in archive:
                if not entry.isfile() or not entry.name.endswith('.flac'):
                    continue
                path=Path('utterances')/Path(entry.name).name
                data=archive.extractfile(entry).read()
                assert len(data)==entry.size and data[:5]==b'fLaC\0'
                path.write_bytes(data)
                # STREAMINFO packs the sample rate and total sample count into 64 bits.
                info=int.from_bytes(data[18:26],'big')
                assert info >> 44 == 16000
                duration+=info & ((1<<36)-1)
                files.append(path)
                if duration>=68400*16000:
                    break
        stream.stdout.close()
    assert duration>=68400*16000
    files.sort(key=lambda p:tuple(map(int,p.stem.split('-'))))
    assert len(set(files))==len(files)
    print('Complete sources in selection pool',len(files),flush=True)
    return files


def requests(files):
    rows=[]
    sources=['file\tflac_sha256\tpcm16_sha256\tframes\n']
    log=['chapter\twav_sha256\tframes\n']
    seen=set()
    expected=hashlib.sha256()
    pos=0
    # Group only by the original chapter ID and preserve the utterance order.
    # No fades, pauses, sample-rate conversion or gain.
    for chapter, members in groupby(files,key=lambda p:p.stem.rsplit('-',1)[0]):
        paths=list(members)
        path=Path(chapter+'.wav')
        subprocess.run(['sox','-D','--combine','concatenate',*paths,
                        '-e','signed-integer','-b','32',path],check=True)
        with wave.open(str(path)) as w:
            n=w.getnframes()
            assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(16000,1,4)
            for src in paths:
                original=subprocess.check_output(['flac','-sdc','--force-raw-format',
                                                  '--endian=little','--sign=signed',src])
                frames=len(original)//2
                pcm=w.readframes(frames)
                assert len(pcm)==4*frames and original[::2]==pcm[2::4] and original[1::2]==pcm[3::4]
                assert not any(pcm[::4]) and not any(pcm[1::4])
                h=hashlib.sha256(original).hexdigest()
                assert h not in seen
                seen.add(h)
                sources.append(f'{src.name}\t{sha(src)}\t{h}\t{frames}\n')
                remaining=max(0,LIMIT-pos-w.tell()+frames)
                expected.update(pcm[:remaining*4])
            assert w.tell()==n
        log.append(f'{path}\t{sha(path)}\t{n}\n')
        if pos+n>LIMIT:
            remaining=LIMIT-pos
            if remaining:
                rows.append(f'{path}\t0\t{remaining}\n')
            Path('fits.tsv').write_text(''.join(rows))
            if remaining:
                rows.pop()
            rows.append(f'{path}\t0\t{remaining+1}\n')
            Path('over.tsv').write_text(''.join(rows))
            Path('limit-sources.tsv').write_text(''.join(sources))
            Path('chapters.tsv').write_text(''.join(log))
            Path('expected.sha256').write_text(expected.hexdigest()+'\n')
            print('Verified recordings',len(seen),'chapters',len(rows),'frames',LIMIT,
                  'SHA-256',expected.hexdigest(),flush=True)
            return
        rows.append(f'{path}\n')
        pos+=n
    raise ValueError('Insufficient frames')


def check(binary):
    p=subprocess.run([binary,'wav','over.tsv','over.wav','over.map'],capture_output=True)
    assert p.returncode==1 and b'exceeds RIFF' in p.stderr,p.stderr
    assert not list(Path('.').glob('over.wav*')) and not list(Path('.').glob('over.map*'))
    print('Rejected', (LIMIT+1)*4, 'data bytes. No output or stage left.',flush=True)
    subprocess.run([binary,'wav','fits.tsv','fits.wav'],check=True)
    digest=hashlib.sha256()
    with wave.open('fits.wav') as f:
        assert (f.getnframes(),f.getnchannels(),f.getframerate(),f.getsampwidth())==(LIMIT,1,16000,4)
        while data:=f.readframes(1024*1024):
            digest.update(data)
    assert digest.hexdigest()==Path('expected.sha256').read_text().strip()
    assert Path('fits.wav').stat().st_size==44+LIMIT*4
    print('Verified',LIMIT*4,'data bytes and',44+LIMIT*4,'WAV bytes.',digest.hexdigest())


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Requires assertions')
    if sys.argv[1]=='prepare':
        requests(prepare())
    elif sys.argv[1]=='check':
        check(sys.argv[2])
    else:
        raise SystemExit('use prepare or check BINARY')
