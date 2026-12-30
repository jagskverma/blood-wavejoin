#!/bin/sh
# Run in the prepared edges directory. Only mount our own private image.
set -eu
binary=$1
base=$(mktemp -d /private/tmp/wavejoin-full.XXXXXX)
vol="$base/destination"
mkdir "$vol"
hdiutil create -quiet -size 16m -fs HFS+ -volname WavejoinTest "$base/scratch.dmg"
hdiutil attach -quiet -nobrowse -mountpoint "$vol" "$base/scratch.dmg"
trap 'hdiutil detach -quiet "$vol" && rm -f "$base/scratch.dmg" "$base/err"' EXIT
test -f stereo.tsv
avail=$(df -k "$vol" | awk 'END {print $4}')
test "$avail" -gt 100
test "$avail" -lt 46000
if "$binary" wav stereo.tsv "$vol/full.wav" "$vol/full.tsv" 2>"$base/err"; then
  echo 'Expected a real write failure' >&2
  exit 1
else
  test "$?" -eq 1
fi
grep -F 'output write failed' "$base/err"
test -z "$(find "$vol" -maxdepth 1 -name 'full.*' -print)"
echo "16 MiB HFS+ volume, $avail KiB available. No destination or stage left."
