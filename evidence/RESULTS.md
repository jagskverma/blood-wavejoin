# Measured results

Each row gives median ms / p90 ms / PCM MiB per second / median peak MiB. P90 is rank 27 of 30. RSS uses nine separate launches. Round zero is excluded. The last two columns give baseline ÷ Wavejoin for median latency and median peak RSS. A value below one favors the baseline.

| Inputs | Output | Wavejoin | FFmpeg | SoX | Time FF / SoX | RSS FF / SoX |
|---|---|---:|---:|---:|---:|---:|
| FSDD · 40 | PCM | 2.481 / 2.943 / 119.1 / 1.984 | 41.341 / 48.355 / 7.1 / 13.344 | 6.686 / 7.151 / 44.2 / 6.938 | 16.665× / 2.695× | 6.724× / 3.496× |
| FSDD · 40 | WAV | 2.204 / 2.502 / 134.0 / 1.984 | 37.247 / 39.586 / 7.9 / 13.312 | 5.792 / 6.431 / 51.0 / 6.938 | 16.898× / 2.628× | 6.709× / 3.496× |
| FSDD · 40 | WAV + map | 2.329 / 2.595 / 126.8 / 2.000 | — | — | — | — |
| FSDD · 400 | PCM | 6.665 / 6.987 / 392.8 / 2.156 | 185.864 / 204.584 / 14.1 / 13.547 | 16.119 / 17.299 / 162.4 / 10.641 | 27.885× / 2.418× | 6.283× / 4.935× |
| FSDD · 400 | WAV | 6.608 / 7.314 / 396.2 / 2.156 | 184.319 / 191.662 / 14.2 / 13.531 | 15.807 / 17.493 / 165.6 / 10.641 | 27.894× / 2.392× | 6.275× / 4.935× |
| FSDD · 400 | WAV + map | 6.256 / 6.631 / 418.5 / 2.250 | — | — | — | — |
| LibriSpeech · 12 | PCM | 2.541 / 3.036 / 897.3 / 1.953 | 52.607 / 59.953 / 43.3 / 13.672 | 8.318 / 9.589 / 274.1 / 6.609 | 20.707× / 3.274× | 7.000× / 3.384× |
| LibriSpeech · 12 | WAV | 2.437 / 2.580 / 935.5 / 1.953 | 51.706 / 52.974 / 44.1 / 13.641 | 8.167 / 8.659 / 279.1 / 6.609 | 21.220× / 3.352× | 6.984× / 3.384× |
| LibriSpeech · 12 | WAV + map | 2.447 / 2.655 / 931.7 / 1.953 | — | — | — | — |
| LibriSpeech · 120 | PCM | 8.904 / 10.175 / 3215.4 / 1.969 | 363.981 / 396.909 / 78.7 / 13.734 | 42.916 / 55.795 / 667.1 / 7.797 | 40.879× / 4.820× | 6.976× / 3.960× |
| LibriSpeech · 120 | WAV | 8.928 / 13.446 / 3206.7 / 1.969 | 361.055 / 462.950 / 79.3 / 13.828 | 43.080 / 53.804 / 664.6 / 7.797 | 40.441× / 4.825× | 7.024× / 3.960× |
| LibriSpeech · 120 | WAV + map | 8.821 / 9.617 / 3245.6 / 2.000 | — | — | — | — |

## I/O pilot

Separate locked FSDD PCM runs. Median of 12 pilot and 30 release launches. These runs were separated in time. Host load, cache state and path resolution can also affect the difference.

- FSDD · 40 clips went from 2.899 to 2.481 ms. Pilot ÷ release was 1.169×.
- FSDD · 400 clips went from 9.724 to 6.665 ms. Pilot ÷ release was 1.459×.
