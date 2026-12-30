# Wavejoin

Join local PCM WAV recordings in manifest order on macOS. Write raw little-endian PCM or one RIFF/WAVE file. Optionally write a TSV frame map. No decoder, resampling, dithering, gain, fades, silence detection or metadata copying runs in the product.

## Compact release on Apple M5

**119,429 bytes**, down 52.78% from 252,901 bytes and 6.12% smaller than the installed SoX executable (127,216 bytes). FFmpeg was 441,728 bytes. Counts exclude shared libraries.

Across 12 alternating comparisons against the previous Wavejoin, the compact build used 0.35–10.08% less median time and less median peak RSS. Each comparison pools 300 measured launches per build and 18 separate memory readings. P90 improved on 11 jobs. On 40-digit raw PCM it rose from 2.110 to 2.124 ms. This is a small observed tail loss. The host is shared, and the smallest differences may reflect noise.

A separate three-tool run used 572 distinct speech recordings across four batches. Wavejoin had the lowest median elapsed time and median peak RSS on all eight matched jobs. Times include launch and file I/O with warm filesystem caches. Each cell uses 30 timed launches and nine separate memory measurements.

| Matched measure | Wavejoin | FFmpeg ÷ Wavejoin | SoX ÷ Wavejoin |
|---|---:|---:|---:|
| Median elapsed time | 2.159–8.390 ms | 17.157–45.966× | 2.460–5.488× |
| Median peak RSS | 1.875–2.031 MiB | 6.662–7.161× | 3.467–5.238× |

The 120-passage LibriSpeech batch contains 938.125 seconds of audio. Writing WAV took a median 8.024 ms with Wavejoin, 368.818 ms with FFmpeg and 44.038 ms with SoX. The separate WAV plus map run took 8.745 ms. See the [full measurements](evidence/COMPACT.md) for throughput, p90, memory and per-job ratios.

New [recording checks](COVERAGE.md) cover original stereo, lossless 8- and 32-bit representations, a naturally truncated file, a full disk image and the precise RIFF capacity. Duplicate top-level fmt or data rejection remains unverified. All evidence uses genuine human speech.

## Build and run

Run from `wavejoin/`. Put Blood 0.0.25 on PATH or set `BLOOD` to its executable. The build script uses one compiler thread, a project-specific external cache and a private database in the output directory.

```sh
./build.sh
./build/wavejoin --help
./build/wavejoin wav manifest.tsv narration.wav timing.tsv
./build/wavejoin pcm manifest.tsv narration.pcm
```

Use fresh output names. A manifest contains one UTF-8 path per line. Paths resolve against the process working directory. Spaces are literal. Blank lines are ignored. LF and CRLF work. A path can have two tab-separated decimal frame indices. Start is inclusive, end is exclusive. Both are required for a trim. A frame includes all channels. The first frame is zero. For example, from the prepared corpus directory below, this command selects the first 1,000 frames and then all of the next passage.

```sh
printf 'speech/84-121123-0000.wav\t0\t1000\nspeech/84-121123-0001.wav\n' > excerpt.tsv
"$bin/wavejoin" wav excerpt.tsv excerpt.wav excerpt.map
```

The map columns are `path`, `source_start`, `source_end`, `output_start`, `output_end` and `rate_hz`. Divide a frame index by the rate for seconds. In the FSDD retake check, the first clip changed from 2,384 to 3,661 frames. The next clip moved forward 1,277 frames. All 40 map rows and the full decoded output matched. Exit codes are 0 for success, 1 for processing failure and 2 for usage errors.

## Format and failure contract

- Accept integer PCM tag 1 and full-width WAVE_FORMAT_EXTENSIBLE PCM. Accept mono or stereo, 8-bit unsigned or 16/24/32-bit signed little-endian. Accept an unspecified or standard center / left-right speaker mask. Check rate, byte rate, block alignment, bit depth and channels. All clips must match. Output WAV uses tag 1. An odd payload gets one pad byte outside the data length.
- Check the complete RIFF extent against the file length. Walk top-level chunks with word padding. Skip unknown payloads. Require one fmt and one nonempty data chunk with complete frames. Reject RF64, RIFX, float, compressed input, extra bytes outside RIFF, duplicate fmt or data and oversized WAV output. Raw PCM has no RIFF size limit.
- Use a stable regular manifest up to 8 MiB and at most 4,096 clips. Each clip holds one open descriptor. Allow headroom for the manifest, stages and process descriptors. Raise the shell soft limit if necessary. Paths cannot contain NUL, tabs, CR or LF. No comment or escape syntax.
- Preflight before creating outputs. Retain open input descriptors so renaming a path cannot switch the selected recording. Leave sources unchanged during a run. Concurrent in-place edits can still change samples. A 128-byte header window and a 64 KiB audio buffer (128 KiB for payloads of at least 1 MiB) bound streaming storage. The manifest, clip records and descriptor count grow with the batch.
- Write to private sibling files and close them before publishing each via an exclusive hard link. Existing files, input aliases and symlinks cannot be overwritten. Requires a local filesystem with hard links and writable parent directories. On an ordinary map failure the program rolls back the new audio path. Use a private, stable directory and wait for exit 0. Publication of two paths is not one atomic transaction. Interruption, concurrent directory changes or cleanup failure may leave a stage or a complete file. There is no fsync durability guarantee.

## Reproduce

Use a new directory outside the project. The harness owns fixed names there. The captured run used a separate release directory with a symlink to the extracted FSDD tree. The downloads are pinned in [corpus.py](corpus.py). The test and comparison tools require Python 3.12+ with WAVE_FORMAT_EXTENSIBLE support, curl, FFmpeg, flac and SoX. Use the [recorded versions](evidence/host.txt) to match the WAV hashes, including the muxer's encoder tag. The product requires none of them.

```sh
set -eu
root=$PWD
export WAVEJOIN_CACHE=$(mktemp -d /private/tmp/wavejoin-cache.XXXXXX)
export OUT=build/verified
./build.sh wavejoin bench
bin="$root/$OUT"
data=$(mktemp -d /private/tmp/wavejoin-corpus.XXXXXX)
cd "$data"
python3 "$root/corpus.py" prepare
cmp sources.tsv "$root/evidence/sources.tsv"
"$bin/bench" "$bin/wavejoin" test
python3 "$root/corpus.py" check
python3 "$root/corpus.py" studio "$bin/wavejoin"
cmp studio-sources.tsv "$root/evidence/studio-sources.tsv"
"$bin/bench" "$bin/wavejoin" release 30 > compact.csv
python3 "$root/report.py" "$data" > comparisons.json
```

Use an empty OUT directory and fresh cache for a clean build. With a different FFmpeg version, check the source and decoded PCM hashes separately if only the WAV wrapper changed. The macOS sandbox can deny `/usr/bin/time -l` access to RSS. Run the harness where the counters are available. The harness exits on missing measurements. It acquires `/tmp/blood-apps-comparison.lock` via advisory flock before any timing or RSS series.

Run the [additional checks](COVERAGE.md) and [paired comparison](METHOD.md#compact-release-comparison) from this shell. See [the test log](evidence/compact-tests.log), [results](evidence/COMPACT.md) and [implementation decisions](DECISIONS.md). No recordings are included. Source distribution terms for Wavejoin have not been assigned. The [Blood MIT notice](BLOOD-LICENSE.txt) applies to Blood. Corpus terms are separate.
