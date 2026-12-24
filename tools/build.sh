#!/usr/bin/env bash
# VeriBoard dual-track build (Track A: local rustc, zero external crates).
#   tools/build.sh [release|debug]
set -euo pipefail
cd "$(dirname "$0")/.."
MODE="${1:-release}"
python3 compat.py
mkdir -p dist
if [ "$MODE" = "debug" ]; then
  rustc --edition 2021 -C opt-level=0 -C debuginfo=0 -C panic=abort -o dist/veriboard build/rs/main.rs
else
  # Linker script: move .eh_frame to the end of the image so it can be
  # stripped after linking (panic=abort never unwinds; saves ~140 KB).
  ld --verbose 2>/dev/null | sed -n '/^====/,/^====/p' | sed '1d;$d' > build/default.ld
  python3 - <<'PY'
import re
s = open('build/default.ld').read()
s = re.sub(r'\n  \.eh_frame_hdr\s*:[^\n]*\n', '\n', s)
s = re.sub(r'\n  \.eh_frame\s*:\s*ONLY_IF_RO[^\n]*\n', '\n', s)
s = re.sub(r'\n  \.eh_frame\s*:\s*ONLY_IF_RW[^\n]*\n', '\n', s)
s = s.replace('\n  .bss            :', '\n  .eh_frame : { KEEP (*(.eh_frame)) *(.eh_frame.*) }\n  .bss            :', 1)
open('build/eh_last.ld', 'w').write(s)
PY
  rustc --edition 2021 -C opt-level=z -C lto=fat -C codegen-units=1 -C strip=symbols -C panic=abort \
    -C target-cpu=x86-64-v2 -C target-feature=+crt-static -C relocation-model=static \
    -C link-arg=-Wl,-T,build/eh_last.ld -C link-arg=-Wl,--gc-sections \
    -C link-arg=-Wl,--build-id=none -C llvm-args=-enable-machine-outliner=always \
    -o dist/veriboard build/rs/main.rs
  objcopy --remove-section=.eh_frame dist/veriboard
fi
SIZE=$(stat -c%s dist/veriboard)
echo "built dist/veriboard (${SIZE} bytes, mode=${MODE})"
