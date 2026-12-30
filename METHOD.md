# Data and measurement protocol

## Recordings and attribution

[Source ledger](evidence/sources.tsv) gives the path, SHA-256 of the original file, SHA-256 of the input WAV, SHA-256 of the full decoded PCM and frame count for every selected source. The 584 main source PCM hashes and three additional studio PCM hashes are distinct. The 572 benchmark recordings appear in disjoint batches. Each comparison replays the same batch for each tool and round. There are no duplicate clips within a batch. All material stays outside the project and dashboard.

**Free Spoken Digit Dataset.** [Jakobovski and FSDD contributors, commit 26eb9aa](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/26eb9aaf76e81b692f806f9140c2d2777410d7a1), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The pinned GitHub source archive has SHA-256 `9a68686ad29274bd0affde81b244953e677c9d7048dfb8acaf1168d7758bafab`. Use the original mono 8 kHz 16-bit WAVs. In ascending take order, visit George, Jackson, Lucas, Nicolas, Theo and Yweweler. Within each speaker and take, visit digits 0 through 9. These are isolated digits with no chapter order. Select zero-based ranges [0,40), [40,440) and [440,445) for the two measured batches and a separate trim check. Replace the first George zero with take 11 for an untimed revision check. Trims and joins are modifications. Keep FSDD-derived audio under its attribution and share-alike terms when sharing.

**LibriSpeech dev-clean.** [OpenSLR 12](https://www.openslr.org/12/), © 2014 Vassil Panayotov, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit Vassil Panayotov, Guoguo Chen, Daniel Povey and Sanjeev Khudanpur, *LibriSpeech: An ASR corpus based on public domain audio books* (2015). The archive matches OpenSLR's [MD5](https://www.openslr.org/resources/12/md5sum.txt) `42e2234ba48799c1f50f24a7926300a1`. SHA-256 is `76f87d090650617fca0cac8f88b9416e0ebf80350acb97b343a85fa903728ab3`.

Sort dev-clean FLACs numerically by reader, chapter and utterance. Preserve utterance order within chapters. Select [0,12), [12,132), [132,135) and [135,138) for the two measured batches, extensible and transcript checks. The larger batch crosses chapter and reader boundaries. This workload assembles passages from several books. The source credits are in SPEAKERS.TXT and CHAPTERS.TXT.

- Christie Nowak (84) reads *Count of Monte Cristo* and *Divine Comedy*.
- Peter Eastman (174) reads *Martin Pippin in the Apple Orchard*, *Passionate Friends* and *Miserables Vol. 2*.
- Mark Nelson (251) reads *People of the Black Circle*.

Untimed preparation decodes losslessly at 16 kHz, mono, signed 16-bit. FFmpeg writes WAV with its normal LIST/INFO software tag. The transcript check also carries the original utterance text as an INFO comment via FFmpeg and uses filenames with spaces. Its data offsets are 192, 238 and 188. One nested comment has 101 bytes plus pad. For the extensible check, flac writes WAVE_FORMAT_EXTENSIBLE. The script compares every decoded WAV to a fresh raw decode from the source FLAC with flac. No rate change or channel conversion. See [exact commands](corpus.py).

**HiTZ-Aholab studio speech.** [Basque corpus, Zenodo 17952596](https://zenodo.org/records/17952596), Eva Navas, Inmaculada Hernaez Rioja, Ibon Saratxaga, Jon Sanchez, Víctor García Romillo, Mariana Flores Ríos and Aitor Bellanco. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Antton read the sentences in a studio. These are human source recordings. For this separate untimed check, request bytes 0 through 8,388,607 inclusive of hitz_aholab_eu_antton.tar.gz. Verify the prefix SHA-256 `e0aac41d33ffc6280ffa0d00a6120062a7a4bf4eb5c705f821e4ad4c691e1422`. Read the first three complete WAV members in archive order. The [ledger](evidence/studio-sources.tsv) pins these original files. No conversion. The joined output combines all three.

## Validation

[Blood harness](bench.blood) invokes the real CLI. Python wave independently reads each input and computes the expected little-endian PCM, boundaries and rate. The two trim suites use CRLF manifests, retain exactly frame 1 of the first clip and select [i+1, frames−i−3) on each later zero-based row i. The harness compares all PCM bytes and TSV rows. For the WAV pass, Python checks 16 files for sample rate, channels, sample width, frame count and every sample. The four measured batches account for 17,732,740 frames per output mode and tool. WAV wrappers differ between tools. Each measured WAV must match its own independently validated reference byte for byte. Raw runs must match the common reference. Map runs also match the reference TSV. Verification and deletion occur outside the timer.

[CLI log](evidence/tests.log) includes 17 expected failures. These exercise real files with invalid ranges, unreadable paths, input and manifest collisions, output collisions, unavailable staging paths, mismatched 8/16 kHz input and a genuine FLAC supplied as WAV. The suite checks the originals and rollback. No headers were handcrafted and no recordings were damaged to provoke errors.

The separate [studio check](evidence/studio.log) covers 48 kHz mono 24-bit input. Original files contain JUNK, bext, a 40-byte fmt, minf, elm1 and data at payload offset 1,024, followed by regn, umid and DGDA. NEU_08056 has an odd 714,747-byte data chunk before the trailing metadata. All 446,587 frames matched in raw PCM and the independent WAV decode. The check verifies all map rows, the RIFF size, 1,339,761-byte data length and one final pad byte.

See [additional coverage](COVERAGE.md) for the new width, stereo, truncated-file, full-filesystem and RIFF size checks. No original duplicate fmt or data recording was found.

## Matched commands

| Batch | Seconds | WAV input bytes | PCM output bytes |
|---|---:|---:|---:|
| FSDD 40 | 19.355125 | 311,442 | 309,682 |
| FSDD 400 | 171.587250 | 2,762,996 | 2,745,396 |
| LibriSpeech 12 | 74.7000625 | 2,391,338 | 2,390,402 |
| LibriSpeech 120 | 938.125000 | 30,029,360 | 30,020,000 |

For each B in digits40, digits400, book12 and book120, the harness uses equivalent commands to the following. INPUTS stands for the ordered argument vector of paths, with one argument per path. The manifest and concat list already exist at launch. All tools create the same fresh destination name on the same volume.

```text
wavejoin pcm B.tsv result.pcm
ffmpeg -nostdin -v error -f concat -safe 0 -i B.ffconcat -c:a copy -f s16le result.pcm
sox -D --combine concatenate INPUTS -t raw -e signed-integer -b 16 -L result.pcm

wavejoin wav B.tsv result.wav
ffmpeg -nostdin -v error -f concat -safe 0 -i B.ffconcat -c:a copy -f wav result.wav
sox -D --combine concatenate INPUTS -t wav result.wav

wavejoin wav B.tsv result.wav result.map
```

FFmpeg stream-copies PCM. SoX disables dithering, inherits input rate and channels and uses no effects. The optional Wavejoin map is a separate workload. The comparisons omit trims and maps. SoX argument preparation runs outside timing. Its argument transfer through process launch remains timed. Wavejoin and FFmpeg parse manifests inside the timer.

Run one excluded warm-up per cell, then 30 timed trials with cyclic start order. Each trial is a fresh child. The Blood timer encloses Process.run_status, from launch through I/O, close and exit. Nine separate RSS trials per cell use macOS `/usr/bin/time -l` with one more excluded warm-up. RSS means the median of process peak resident bytes. Throughput divides raw PCM MiB by median seconds. No cache flushing, CPU pinning or storage sync. These are warm-cache local CLI costs on a shared host. They include startup. Cold-storage and sustained server performance remain unmeasured. The lock serializes participating performance runs only. Compare with the [host metadata](evidence/host.txt) and [compact raw rounds](evidence/compact.csv). The [previous release](evidence/release.csv) and its [table](evidence/RESULTS.md) remain available. Round zero is warm-up. Position is zero-based.

The [pilot](evidence/before.csv) used 12 timing trials after one warm-up on the two FSDD PCM batches. To reproduce its source, copy the package to a temporary directory, restore [the prior source](evidence/prior.patch) as below, then apply [this patch](evidence/pilot.patch) there with `patch -p0 < evidence/pilot.patch`, build and use `bench PATH_TO_PILOT pilot 12` from the prepared directory. Preserve the pilot CSV as before.csv beside release.csv for the optional report section.

## Compact release comparison

The [current table](evidence/COMPACT.md) separates the three-tool series from two alternating trials of compact versus prior. The latter switch start order every round for PCM, WAV and WAV with a map. The same prepared references check both builds. [100 rounds](evidence/paired-buffered.csv) and a [200-round confirmation](evidence/paired-confirm.csv) give 300 time samples and 18 independent RSS samples per build per job after excluding the warm-up for each series. The pooled p90 uses rank 270. Separate runs had different host loads, so compare builds within a series. Some corpus downloads were active during the first series. The lock covers cooperating benchmark processes only.

The [earlier compact trial](evidence/paired.csv) had a 64 KiB buffer and formatted one string per map row. Of 12 paired medians, FSDD 400 with map regressed 0.4% and LibriSpeech 120 WAV regressed 0.8%. The final candidate uses up to 128 KiB for larger joins and appends fields directly. Both changes were tested together. All 12 medians improved in each final series. P90 varied more. In the first 100-round run FSDD 400 WAV and LibriSpeech 12 with map had higher p90. In the pooled result only FSDD 40 PCM had higher p90.

Rebuild the comparison binary from the current source with the preserved [reverse patch](evidence/prior.patch). Run after the README steps. The previous binary was the unmodified release. The rebuild matched its SHA-256 on this host.
    
```sh
prior=$(mktemp -d /private/tmp/wavejoin-prior.XXXXXX)
cp "$root"/{wavejoin.blood,package.blood,build.sh} "$prior/"
(cd "$prior" && patch -p0 < "$root/evidence/prior.patch" && OUT=build WAVEJOIN_PROFILE=prior ./build.sh)
cd "$data"
"$bin/bench" "$bin/wavejoin" release 100 "$prior/build/wavejoin" > paired-buffered.csv
"$bin/bench" "$bin/wavejoin" release 200 "$prior/build/wavejoin" > paired-confirm.csv
python3 "$root/report.py" "$data" > comparisons.json
```

The benchmark executable is separate from the measured program. Two subsequent harness edits added the damaged-file test and removed an argument copy outside the timer. They did not change the measured Wavejoin executable.
