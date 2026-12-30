# Implementation decisions and audit

## Product

[wavejoin.blood](wavejoin.blood) implements the CLI, manifest, format validation, streaming, WAV encoding, frame map and rollback. [package.blood](package.blood) names the entry point and allowed symbols. Blood handles all product logic. No C bridge, shell, Python interpreter, media codec or comparison executable runs in the product. The release executable links only libSystem. It uses standard macOS file APIs directly through Blood FFI.

Blood's high-level whole-file I/O is suitable for the small manifest. It does not express the whole seek, stage and no-replace publication sequence. The product uses open, lseek, pread, write, close, mkstemp, link and unlink. Retaining the selected descriptors avoids a second open and protects against path substitution after preflight. This trades descriptor capacity for a simpler streaming pass. Shell redirection to stdout would lose the failure contract.

The initial implementation made a read per chunk header, wrote each clip independently and wrote one map line at a time. The prior release reads a 128-byte header window with a fallback for distant chunks, packs frames from adjacent clips into 64 KiB writes and buffers map lines. For the original 400 canonical inputs this reduces header reads from 1,200 to 400 and full-success PCM writes from 400 to 42, assuming no short writes. The release also checks manifest size and stray CR. The [pilot comparison](evidence/RESULTS.md) measures the combined changes. Other tools also sped up between series, so the result cannot isolate the effect of buffering.

## Compact binary

The 252,901-byte original used opt 3. With that source, opt 3 plus full LTO produced 201,799 bytes, opt s plus full LTO 168,823 and opt z plus full LTO 152,535. Stripping the last binary did not shrink it. The installed SoX is 127,216 bytes.

The product now scans LF and tab bytes directly in validated UTF-8. ASCII separators cannot bisect a multibyte character. Parsing unsigned indices in one pass checks against the maximum possible 32-bit data length after every digit, avoiding integer overflow and generic parser code. The existing filesystem checks and error messages remain. Stereo frame math, WAV parsing, exclusive publication and all input descriptors follow the same execution path.

[build.sh](build.sh) runs Blood with opt z and full LTO. A small [POSIX clang wrapper](toolchain/clang) supplies two Apple linker section-placement options for the product link only. This seed has no direct linker-flag option. The wrapper moves Blood's immutable source-location and blame tables from __TEXT into spare space in the existing __DATA_CONST segment. Both tables stay in the binary, with no changes to LLVM IR, machine code after linking, checks or runtime protections. Apple arm64 segments round up to 16 KiB boundaries. This layout saves one page. The compact build selects Apple Command Line Tools when installed. The prior profile retains the original compiler lookup through PATH. Both documented builds reproduced their measured SHA-256 digests here. Other toolchains can produce different layouts, so recheck the file length when changing the compiler. The alternative profile WAVEJOIN_PROFILE=prior skips the wrapper and uses opt 3.

The 119,413-byte intermediate build still used the original output buffering and string interpolation for maps. The final 119,429-byte version writes map fields directly into a reusable byte buffer. PCM buffering stays at 64 KiB below 1 MiB of output and rises to 128 KiB for larger jobs. [Paired evidence](evidence/COMPACT.md) shows lower median latency and peak RSS for all 12 jobs. One p90 increased by 14 microseconds. See [the binary audit](evidence/compact-build.txt).

## Separate tooling

- [build.sh](build.sh) uses POSIX shell for the bootstrap and cache paths. A Blood build driver would need a prior compiler invocation. The script invokes the specified seed and selects the link wrapper described above. The default target builds the CLI alone. The explicit bench target compiles [bench.blood](bench.blood), a separate entry point. No script runs at product startup.
- The Blood benchmark and test runner uses libSystem flock to coordinate with other processes, fileno and fopen to open the shared lock, and memcmp for full comparisons. It launches installed FFmpeg and SoX. They supply independent real baselines. A Blood reimplementation would measure a different tool. Blood's clock measures latency. macOS time supplies per-child peak RSS because Process.run_status does not return it. These are test and benchmark dependencies only.
- [corpus.py](corpus.py) uses Python's standard archive, digest and wave libraries plus curl, FFmpeg and flac outside timing. Blood code could parse a second WAV header, but the standard decoder provides an independent oracle. The seed has no equivalent ready-to-use FLAC decoder for this pipeline. The script pins archives, prepares the lossless WAVs and expected bytes and checks the independently decoded WAVs. No Python audio package is needed.
- [edges.py](edges.py) and [limit.py](limit.py) extend the same offline Python wave oracle. They need range downloads, FLAC decoding, corpus digests and independent header checks. SoX prepares chapters outside timing. The product and timed paths do not import these scripts. [disk-full.sh](disk-full.sh) uses shell and macOS hdiutil to manage a disposable real filesystem. A Blood simulation would not exercise an actual out-of-space write. The CLI and edge comparisons still run in Blood.
- [report.py](report.py) formats CSV evidence as Markdown and JSON after measurement. The Python standard library supplies CSV parsing, statistics and output encoding in one pass alongside the oracle. A second Blood reporting executable would add a build target and duplicate the offline data tooling. It never launches a comparison tool. The Blood harness owns command construction, validation, rotation, timing, RSS extraction and raw record emission.
- The status JSON is a static checkpoint for the existing dashboard. It carries measurements only. The dashboard has no role in the CLI.

## Audit commands

```sh
export XDG_CACHE_HOME="$WAVEJOIN_CACHE"
seed="${BLOOD:-blood}"
"$seed" --db build/verified/db check
"$seed" --db build/verified/db lint
otool -L build/verified/wavejoin
wc -c build/verified/wavejoin
```

The seed accepted the package. Lint reported one advisory about adjacent string parameters in the benchmark command helper. No product diagnostics. The executable byte counts exclude shared libraries. FFmpeg and SoX use external libraries, so these sizes do not measure installation footprint.
