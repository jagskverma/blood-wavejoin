"""Validate raw launch records, then format the tables. Never runs a measured tool."""
import sys
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import median

base = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent / 'evidence'
tools = ['wavejoin', 'ffmpeg', 'sox']
names = {'digits40':'FSDD · 40', 'digits400':'FSDD · 400',
         'book12':'LibriSpeech · 12', 'book120':'LibriSpeech · 120'}
frames = defaultdict(int)
for row in csv.DictReader((base/'sources.tsv').open(), delimiter='\t'):
    frames[row['batch']] += int(row['frames'])


def records(file, pilot=False):
    groups = defaultdict(list)
    for row in csv.DictReader((base/file).open()):
        b, mode, r, pos, tool, unit, value = row.values()
        assert b in names and mode in ('pcm','wav','mapped') and unit in ('ns','peak_bytes')
        group = groups[b,mode,unit,tool]
        count = 1 if mode=='mapped' else 3
        assert int(pos) < count and int(r)==len(group) and int(value)>0
        assert tool == tools[(int(r)+int(pos)) % count]
        group.append(int(value))
    for (_,_,unit,_), values in groups.items():
        assert len(values) == (13 if pilot else 31 if unit=='ns' else 10)
        values.pop(0)
    assert len(groups)==(6 if pilot else 56)
    return groups


if __debug__ is False:
    raise SystemExit('Requires assertions')
compact = (base/'compact.csv').exists()
raw = records('compact.csv' if compact else 'release.csv')
table = []
lines = ['# Measured results', '',
         'Each row gives median ms / p90 ms / PCM MiB per second / median peak MiB. '
         'P90 is rank 27 of 30. RSS uses nine separate launches. Round zero is excluded. '
         'The last two columns give baseline ÷ Wavejoin for median latency and median peak RSS. '
         'A value below one favors the baseline.', '',
         '| Inputs | Output | Wavejoin | FFmpeg | SoX | Time FF / SoX | RSS FF / SoX |',
         '|---|---|---:|---:|---:|---:|---:|']
for b, title in names.items():
    for mode in ['pcm','wav','mapped']:
        engines = tools[:1] if mode=='mapped' else tools
        label = 'WAV + map' if mode=='mapped' else mode.upper()
        stats = []
        for tool in engines:
            times = raw[b,mode,'ns',tool]
            ms = median(times)/1e6
            p90 = sorted(times)[26]/1e6
            ram = median(raw[b,mode,'peak_bytes',tool])/2**20
            stats.append((ms,p90,frames[b]*2/2**20*1000/ms,ram))
        cells = [f'{m:.3f} / {p:.3f} / {speed:.1f} / {ram:.3f}' for m,p,speed,ram in stats]
        if mode=='mapped':
            lines.append(f'| {title} | {label} | {cells[0]} | — | — | — | — |')
            continue
        ratios = []
        for k, metric, unit in [(0,'Median launch to exit','ms'),(3,'Median peak RSS','MiB')]:
            ff, sox = [s[k]/stats[0][k] for s in stats[1:]]
            ratios.append(f'{ff:.3f}× / {sox:.3f}×')
            table.append(dict(dataset=f'{title} clips · {label}', metric=metric,
                              **{e:f'{s[k]:.3f} {unit}' for e,s in zip(tools,stats)},
                              note=f'Baseline ÷ Wavejoin · FFmpeg {ff:.3f}×, SoX {sox:.3f}×.'))
        lines.append('| '+' | '.join([title,label,*cells,*ratios])+' |')
if not compact and (base / 'before.csv').exists():
    lines.extend(['', '## I/O pilot', '',
              'Separate locked FSDD PCM runs. Median of 12 pilot and 30 release launches. '
              'These runs were separated in time. Host load, cache state and path resolution can also affect the difference.', ''])
    before = records('before.csv',True)
    for b in ['digits40','digits400']:
        k = (b,'pcm','ns','wavejoin')
        old, new = median(before[k])/1e6, median(raw[k])/1e6
        lines.append(f'- {names[b]} clips went from {old:.3f} to {new:.3f} ms. Pilot ÷ release was {old/new:.3f}×.')
if compact and (base/'paired-buffered.csv').exists():
    lines += ['', '## Alternating runs against the prior build', '',
              'Milliseconds from launch to exit. Each cell pools 100 and 200 timed launches after warm-up. '
              'The last two columns show the median of 18 separate peak RSS readings in MiB. '
              'The change column uses the ratio of medians. Negative values take less time.', '',
              '| Inputs | Output | Prior ms | Compact ms | Change | Prior p90 | Compact p90 | Prior MiB | Compact MiB |',
              '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    paired = defaultdict(list)
    for file, count in [('paired-buffered.csv',100),('paired-confirm.csv',200)]:
        series=defaultdict(list)
        for row in csv.DictReader((base/file).open()):
            b, mode, r, pos, tool, unit, value = row.values()
            assert tool == ['wavejoin','prior'][(int(pos)+int(r))%2]
            group=series[b,mode,unit,tool]
            assert int(r)==len(group) and int(value)>0
            group.append(int(value))
        assert len(series)==48
        for key,values in series.items():
            assert len(values)==(count+1 if key[2]=='ns' else 10)
            paired[key].extend(values[1:])
    for b,title in names.items():
        for mode in ['pcm','wav','mapped']:
            m,tail,ram=[],[],[]
            for tool in ['prior','wavejoin']:
                times=paired[b,mode,'ns',tool]
                rss=paired[b,mode,'peak_bytes',tool]
                assert len(times)==300 and len(rss)==18
                m.append(median(times)/1e6)
                tail.append(sorted(times)[269]/1e6)
                ram.append(median(rss)/2**20)
            label = 'WAV + map' if mode=='mapped' else mode.upper()
            lines.append(f'| {title} | {label} | {m[0]:.3f} | {m[1]:.3f} | {(m[1]/m[0]-1)*100:+.2f}% | '
                         f'{tail[0]:.3f} | {tail[1]:.3f} | {ram[0]:.3f} | {ram[1]:.3f} |')
(base/('COMPACT.md' if compact else 'RESULTS.md')).write_text('\n'.join(lines)+'\n')
print(json.dumps(table,indent=2,ensure_ascii=False))
