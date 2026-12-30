#!/bin/sh
set -eu
cd "$(dirname "$0")"
export BLOOD_THREADS=1 XDG_CACHE_HOME="${WAVEJOIN_CACHE:-${TMPDIR:-/tmp}/wavejoin-seed-$USER}"
# Match the measured Apple toolchain when Command Line Tools are installed.
if [ "${WAVEJOIN_PROFILE:-compact}" = compact ] && [ -x /Library/Developer/CommandLineTools/usr/bin/clang ]; then
  export PATH="/Library/Developer/CommandLineTools/usr/bin:$PATH"
fi
out=${OUT:-build}
mkdir -p "$out"
compiler=${BLOOD:-blood}
for entry in "${@:-wavejoin}"; do
  if [ "$entry" = wavejoin ] && [ "${WAVEJOIN_PROFILE:-compact}" = compact ]; then
    WAVEJOIN_CLANG="$(command -v clang)" PATH="$PWD/toolchain:$PATH" \
      "$compiler" --db "$out/db" build wavejoin.main --release --opt z --lto full -o "$out/wavejoin"
  else
    "$compiler" --db "$out/db" build "$entry.main" --release --opt 3 -o "$out/$entry"
  fi
done
