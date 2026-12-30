# Additional real recording checks

These are correctness checks outside the performance experiment. All recordings and outputs live outside the repository. Use the [primary corpus instructions](README.md#reproduce) first. The checks below expect the same shell variables and fresh directories. Pin Python 3.15.0, FFmpeg 8.1, SoX 14.4.2_6 and flac 1.5.0 for identical wrapper hashes.

## Format, damaged input and disk-full checks

```sh
mkdir "$data/edges"
cd "$data/edges"
python3 -B "$root/edges.py" prepare "$data"
cmp edge-sources.tsv "$root/evidence/edge-sources.tsv"
"$bin/bench" "$bin/wavejoin" edges
python3 -B "$root/edges.py" check
"$root/disk-full.sh" "$bin/wavejoin"
```

[File hashes](evidence/edge-sources.tsv) cover source and prepared WAVs. [Results](evidence/edges.log) include independent decoded PCM digests. For each valid batch use [i+1, frames−3−i) at zero-based row i. The Blood harness checks the raw output, offsets, and both rejection modes. Python wave independently checks each WAV and every sample.

- **Stereo.** [HCRC Map Task Corpus](https://groups.inf.ed.ac.uk/maptask/maptasknxt.html), © 2007 Human Communication Research Centre, [CC BY 4.0 for the dialogue recordings](https://groups.inf.ed.ac.uk/maptask/signals/dialogues/00LICENSE.html). Use the first two dialogue WAVs in the [directory](https://groups.inf.ed.ac.uk/maptask/signals/dialogues/), q1ec1 and q1ec2. The publisher combined the original speakers' microphones into separate channels. Both original 20 kHz PCM16 stereo files have distinct channels. The trimmed join preserved 11,982,555 frames.
- **Damaged input.** Comparing the declared RIFF extent with the published lengths for 128 HCRC dialogues identified q6ec2.mix.wav. A full HTTP 200 download had exactly the server's Content-Length of 7,684,096 bytes. The original header declares a 65,334,896-byte file. The [original recording](https://groups.inf.ed.ac.uk/maptask/signals/dialogues/q6ec2.mix.wav) is pinned by SHA-256. Wavejoin rejected it as row two after a valid file, for both WAV and raw output. It left no output or map. If the publisher replaces the file, preparation will stop at the hash check.
- **Unsigned 8-bit.** FSDD Nicolas zero takes 40, 41 and 42 have zero in the low byte of every 16-bit sample. FFmpeg converts to pcm_u8 without losing information. A conversion back to signed PCM16 must recover every input byte. The trimmed join preserved 11,226 frames.
- **Signed 32-bit.** Use LibriSpeech dev-clean utterances [138,141) in [the original numeric order](METHOD.md). FFmpeg widens the 16-bit originals to pcm_s32le. A signed PCM16 round trip must match the independent flac decode. The trimmed join preserved 336,542 frames. These width checks cover file representations. They do not establish 32 bits of recording precision. The FSDD and LibriSpeech credits and terms are in [METHOD.md](METHOD.md).
- **Full filesystem.** [disk-full.sh](disk-full.sh) creates and mounts a fresh 16 MiB HFS+ disk image on macOS. Wavejoin tries to write the 47,930,220-byte stereo payload and a map. The volume really runs out of space. The check requires exit 1, a write error, and no final or staging names. The script detaches the volume and removes its image. [Result](evidence/disk-full.log). Requires hdiutil and permission to mount a local disk image. This covers a full filesystem. Device removal and media failure remain untested.

## RIFF capacity

Use a separate scratch directory with at least 13 GiB free. The test uses the same [LibriSpeech CC BY 4.0 attribution](METHOD.md) for the [train-clean-100 archive](https://www.openslr.org/12/). [limit.py](limit.py) verifies the first 22 ranges of 64 MiB each from the OpenSLR mirror as one pinned SHA-256 prefix. The prefix is only an archive transport. Extract complete FLAC members in archive order until the first whole utterance that reaches 19 hours. Sort by numeric reader, chapter and utterance. SoX losslessly decodes adjacent selected utterances by original chapter, with dithering off and no pause or signal processing. Grouping keeps the WAV count below the 4,096-open-input cap. For each prepared chapter verify the high 16 bits against the original flac decoder and require all low bits to be zero. Reject repeated PCM digests. The last clip is trimmed to the exact request size.

```sh
mkdir "$data/limit"
cd "$data/limit"
python3 -B "$root/limit.py" prepare
cmp limit-sources.tsv "$root/evidence/limit-sources.tsv"
cmp chapters.tsv "$root/evidence/chapters.tsv"
python3 -B "$root/limit.py" check "$bin/wavejoin"
```

The run selected 5,285 utterances, verified 5,237 through the chapter that crosses the boundary, and submitted 108 chapter WAVs. The largest aligned mono PCM32 payload that fits the 32-bit RIFF size with a 36-byte overhead is 4,294,967,256 bytes. The next frame exceeds the limit. [Source ledger](evidence/limit-sources.tsv) and [chapter hashes](evidence/chapters.tsv) cover the material through the last selected chapter. [The check](evidence/limit.log) reads the full output through an independent WAV decoder and compares the payload digest. The request one frame over must fail cleanly with no output or temporary paths.

No licensed original speech file with duplicate top-level fmt or data chunks was identified. Those rejection branches remain unverified. No headers were manufactured or recordings corrupted for any test.
