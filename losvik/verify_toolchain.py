#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Is our JieLi toolchain the one SLOOP's own release was built with? Compare a package we built from SLOOP's
untouched sources with the package SLOOP publishes (docs/firmware/sloop-<version>.fwsc):

  losvik/verify_toolchain.py OURS.fwsc REFERENCE.fwsc
  losvik/verify_toolchain.py --show PACKAGE.fwsc          (what is in a package: its parts, the app's build date)

Both packages are opened down to their parts (tools/fm1pkg_make.py's format, read backwards): the flash head (the SDK's
SPL and the key blob), the app (app.bin, decrypted) and the update loader (ota.bin). Every byte must be the same,
except the build date that the ABOUT page shows (__DATE__ in firmware/src/ui_menu.c: one 11-byte "Mmm dd yyyy" in the
app, which no build can reproduce). A compiler that changed a single instruction, a constant or a layout shows here.

Exit 0: identical but for the date. Exit 1: they differ (the first differences are listed).
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import fm1pkg_make as pk  # noqa: E402

BLOCKS, BLK, KEEP = 20, 0x30, 0x2F
DATE = re.compile(rb"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) [ 0-3][0-9] 20[0-9]{2}\0")


def logical(raw):
    """the .fwsc without its 20 identity marker bytes (web/fm1pkg.js logicalImage)"""
    out = bytearray()
    for i in range(BLOCKS):
        out += raw[i * BLK:i * BLK + KEEP]
    return bytes(out + raw[BLOCKS * BLK:])


def product(raw):
    return "".join(chr((raw[i * BLK + KEEP] - i - 1) & 0xFF) for i in range(BLOCKS) if raw[i * BLK + KEEP] != 0x7D)


def parts(raw):
    """{flash_head, app, ota, product}; checks each CRC on the way (a wrong read would fail them)"""
    lg = logical(raw)
    hdr = bytearray(lg[:0x40])
    pk.enc(hdr, 0, 0x40)
    nfiles = struct.unpack_from("<H", hdr, 8)[0]
    files = {}
    for i in range(nfiles):
        e = bytearray(lg[0x40 + 0x50 * i:0x40 + 0x50 * (i + 1)])
        pk.enc(e, 0, 0x50)
        typ, idx, crc, _, off, size, _ = struct.unpack_from("<HHHHIII", e, 0)
        name = bytes(e[0x40:]).split(b"\0")[0].decode()
        d = lg[off:off + size]
        if pk.crc16(d) != crc:
            raise SystemExit(f"{name}: CRC differs: not a package this tool can read")
        files[name] = d
    flash = files["flash.bin"]
    area = bytearray(flash[0x4000:0x4000 + 0x120 + pk.APP_SLOT])
    pk.sfc(area, 0, len(area), 0, pk.KEY)              # (the SFC cipher is an XOR stream: the same call decrypts)
    app_crc = struct.unpack_from("<H", area, 32 + 2)[0]
    app = bytes(area[0x120:0x120 + pk.APP_SLOT])
    if pk.crc16(app) != app_crc:
        raise SystemExit("app.bin: CRC differs after decryption: not a package this tool can read")
    return dict(flash_head=flash[:0x4000], app=app.rstrip(b"\xFF"), ota=files["ota.bin"], product=product(raw))


def dates(app):
    return [(m.start(), m.group()[:-1].decode()) for m in DATE.finditer(app)]


def show(path):
    p = parts(Path(path).read_bytes())
    print(f"{path}: identity {p['product']}, app {len(p['app'])} B, loader {len(p['ota'])} B, "
          f"build date {', '.join(d for _, d in dates(p['app'])) or 'none found'}")
    return p


def compare(ours, ref):
    a, b = show(ours), show(ref)
    bad = []
    if a["product"] != b["product"]:
        bad.append(f"identity: {a['product']} / {b['product']}")
    for k in ("flash_head", "ota"):
        if a[k] != b[k]:
            bad.append(f"{k}: differs" + (f" (length {len(a[k])} / {len(b[k])})" if len(a[k]) != len(b[k]) else ""))
    da, db = dates(a["app"]), dates(b["app"])
    if len(a["app"]) != len(b["app"]):
        bad.append(f"app: length {len(a['app'])} / {len(b['app'])}")
    elif len(da) != 1 or len(db) != 1 or da[0][0] != db[0][0]:
        bad.append(f"app: the build date is not in one same place ({da} / {db})")
    else:
        o = da[0][0]
        x, y = bytearray(a["app"]), bytearray(b["app"])
        x[o:o + 11] = y[o:o + 11] = b"\0" * 11
        diff = [i for i in range(len(x)) if x[i] != y[i]]
        if diff:
            bad.append(f"app: {len(diff)} bytes differ, the first at 0x{diff[0]:x}: " +
                       ", ".join(f"0x{i:x}" for i in diff[:8]))
    if bad:
        print("toolchain check: FAILED, this build is not SLOOP's:\n  " + "\n  ".join(bad))
        return 1
    print(f"toolchain check: identical to the reference but for the build date ({da[0][1]} / {db[0][1]})")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--show":
        show(sys.argv[2])
    elif len(sys.argv) == 3:
        sys.exit(compare(sys.argv[1], sys.argv[2]))
    else:
        sys.exit(__doc__)
