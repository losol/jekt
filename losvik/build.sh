#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
# Build JEKT: stage SLOOP with Losvik kommune's changes in build/jekt (losvik/overlay.py), build it there with
# SLOOP's own build (BUILDING.md: the JieLi toolchain and the three SDK files), then make the installer site.
#   losvik/build.sh            -> build/jekt/build/felucca.fwsc and build/jekt-site/
#   JIELI_TOOLCHAIN, AC79_SDK  as for ./build.sh
set -e
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
"$PY" losvik/overlay.py build/jekt
VER="$(sed -n 's/^#define FELUCCA_VERSION "SLOOP \([0-9.]*\)".*/\1/p' firmware/src/ui.c)"
[ -n "$VER" ] || { echo "losvik/build.sh: no SLOOP version in firmware/src/ui.c"; exit 1; }
(cd build/jekt && ./build.sh "$@")
if command -v clang >/dev/null && command -v wasm-ld >/dev/null || command -v emcc >/dev/null; then
    (cd build/jekt && "$PY" tools/build_preview.py)          # the editor's audio preview (optional)
fi
rm -rf build/jekt-site
"$PY" build/jekt/web/make_site.py build/jekt/build/felucca.fwsc "$VER" build/jekt-site
echo "JEKT (SLOOP $VER): build/jekt/build/felucca.fwsc, site in build/jekt-site"
echo "  python3 -m http.server 8766 --bind 127.0.0.1 --directory build/jekt-site   # then http://localhost:8766/"
