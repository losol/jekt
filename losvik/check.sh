#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
# Does JEKT still apply to this SLOOP? No FM-1 and no JieLi toolchain needed: stages build/jekt, then runs the
# parts of SLOOP's tests that see the changes (the screen's pages and font on the host, the web pages).
# Run it after every merge from upstream (losvik/UPSTREAM.md). Needs python3 + Pillow, cc; node for the web tests.
set -e
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
"$PY" losvik/overlay.py build/jekt
cd build/jekt
mkdir -p build/gen build/host
for g in font:font icons:icons tables:tables samples:samples drumkits:drumkits fm6_patches:fm6; do
    "$PY" "tools/gen_${g%%:*}.py" "build/gen/felucca_${g##*:}.h" >/dev/null
done
"$PY" losvik/gen_logo.py build/gen/sloop_logo.h
CC="${CC:-cc}"
$CC -O2 -w -Ibuild/gen -Ifirmware/src -o build/host/font_test tests/font_test.c
build/host/font_test | tail -1
$CC -O2 -w -Ibuild/gen -Ifirmware/src -Ifirmware/hal -o build/host/ui_pages_test tests/ui_pages_test.c -lm
build/host/ui_pages_test build/host | tail -1
rm -rf build/site && mkdir -p build/site && "$PY" losvik/site.py build/site   # the front page and the tutorials
if command -v node >/dev/null; then
    node web/test_web.mjs | tail -1
    (cd ../.. && node losvik/starter/make_start.mjs --check && node losvik/starter/test_start.mjs)   # JEKT START
else
    echo "check: no node, the web tests were skipped"
fi
echo "JEKT applies to $(sed -n 's/^#define FELUCCA_VERSION "\(.*\)".*/\1/p' firmware/src/ui.c); the screens: build/jekt/build/host/page-splash.ppm, page-about.ppm, page-tracks.ppm"
