# Measured results

Each row gives median ms / p90 ms / PCM MiB per second / median peak MiB. P90 is rank 27 of 30. RSS uses nine separate launches. Round zero is excluded. The last two columns give baseline ÷ Wavejoin for median latency and median peak RSS. A value below one favors the baseline.

| Inputs | Output | Wavejoin | FFmpeg | SoX | Time FF / SoX | RSS FF / SoX |
|---|---|---:|---:|---:|---:|---:|
| FSDD · 40 | PCM | 2.198 / 2.533 / 134.4 / 1.875 | 37.714 / 38.720 / 7.8 / 13.359 | 6.139 / 6.832 / 48.1 / 6.953 | 17.157× / 2.793× | 7.125× / 3.708× |
| FSDD · 40 | WAV | 2.159 / 2.329 / 136.8 / 1.875 | 37.291 / 38.047 / 7.9 / 13.328 | 5.895 / 6.254 / 50.1 / 6.938 | 17.274× / 2.731× | 7.108× / 3.700× |
| FSDD · 40 | WAV + map | 2.132 / 2.216 / 138.5 / 1.906 | — | — | — | — |
| FSDD · 400 | PCM | 6.499 / 6.866 / 402.9 / 2.031 | 184.332 / 187.420 / 14.2 / 13.578 | 15.984 / 16.485 / 163.8 / 10.641 | 28.364× / 2.460× | 6.685× / 5.238× |
| FSDD · 400 | WAV | 6.367 / 6.736 / 411.2 / 2.031 | 183.609 / 185.816 / 14.3 / 13.531 | 16.092 / 16.868 / 162.7 / 10.641 | 28.840× / 2.528× | 6.662× / 5.238× |
| FSDD · 400 | WAV + map | 6.380 / 7.096 / 410.4 / 2.109 | — | — | — | — |
| LibriSpeech · 12 | PCM | 2.271 / 2.587 / 1004.0 / 1.906 | 51.762 / 53.838 / 44.0 / 13.641 | 8.149 / 8.613 / 279.8 / 6.609 | 22.797× / 3.589× | 7.156× / 3.467× |
| LibriSpeech · 12 | WAV | 2.278 / 2.767 / 1000.7 / 1.906 | 51.112 / 51.745 / 44.6 / 13.641 | 8.047 / 8.489 / 283.3 / 6.625 | 22.435× / 3.532× | 7.156× / 3.475× |
| LibriSpeech · 12 | WAV + map | 2.321 / 2.686 / 982.2 / 1.906 | — | — | — | — |
| LibriSpeech · 120 | PCM | 8.390 / 9.968 / 3412.2 / 1.938 | 365.993 / 397.140 / 78.2 / 13.766 | 45.381 / 47.588 / 630.9 / 7.797 | 43.621× / 5.409× | 7.105× / 4.024× |
| LibriSpeech · 120 | WAV | 8.024 / 9.901 / 3568.1 / 1.938 | 368.818 / 416.440 / 77.6 / 13.875 | 44.038 / 52.427 / 650.1 / 7.797 | 45.966× / 5.488× | 7.161× / 4.024× |
| LibriSpeech · 120 | WAV + map | 8.745 / 9.150 / 3273.8 / 1.969 | — | — | — | — |

## Alternating runs against the prior build

Milliseconds from launch to exit. Each cell pools 100 and 200 timed launches after warm-up. The last two columns show the median of 18 separate peak RSS readings in MiB. The change column uses the ratio of medians. Negative values take less time.

| Inputs | Output | Prior ms | Compact ms | Change | Prior p90 | Compact p90 | Prior MiB | Compact MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| FSDD · 40 | PCM | 1.871 | 1.839 | -1.73% | 2.110 | 2.124 | 1.984 | 1.875 |
| FSDD · 40 | WAV | 1.862 | 1.821 | -2.20% | 1.960 | 1.912 | 1.984 | 1.875 |
| FSDD · 40 | WAV + map | 2.136 | 2.091 | -2.07% | 2.376 | 2.350 | 2.000 | 1.906 |
| FSDD · 400 | PCM | 6.068 | 6.047 | -0.35% | 7.152 | 7.015 | 2.156 | 2.031 |
| FSDD · 400 | WAV | 7.280 | 7.047 | -3.19% | 9.393 | 8.985 | 2.156 | 2.031 |
| FSDD · 400 | WAV + map | 8.114 | 7.878 | -2.91% | 12.922 | 11.587 | 2.250 | 2.109 |
| LibriSpeech · 12 | PCM | 4.514 | 4.294 | -4.88% | 7.167 | 6.247 | 1.953 | 1.906 |
| LibriSpeech · 12 | WAV | 2.530 | 2.412 | -4.63% | 3.858 | 3.732 | 1.953 | 1.906 |
| LibriSpeech · 12 | WAV + map | 2.864 | 2.710 | -5.39% | 3.746 | 3.680 | 1.953 | 1.906 |
| LibriSpeech · 120 | PCM | 10.403 | 9.679 | -6.95% | 18.090 | 14.497 | 1.969 | 1.938 |
| LibriSpeech · 120 | WAV | 8.651 | 7.779 | -10.08% | 11.117 | 8.838 | 1.969 | 1.938 |
| LibriSpeech · 120 | WAV + map | 9.205 | 8.310 | -9.72% | 13.822 | 10.227 | 2.000 | 1.969 |
