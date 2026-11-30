#!/usr/bin/env python3
"""Build the two native-vbcc tool floppies for WebX68k verification.
vbcc1.xdf (A:): VBCCM68K.X + HELLO.C + MINILIB.C  (bootable, Human68k 3.02 base)
vbcc2.xdf (B:): VASMM68K.X + VLINK.X + STARTUP.O + DOSGLUE.O
Same XDF geometry/method as the AURA68 make_disk.py.
"""
import struct, os

SRC = os.path.expanduser("~/workspace/tools/WebX68k/public/system/human302.xdf")
T = os.path.expanduser("~/workspace/tools/vbcc-x68k")
OUTDIR = os.path.join(T, "disks")
SECT = 1024

DISKS = {
    "vcA.xdf": [
        ("VC.X", f"{T}/native/VC.X"),
        ("VBCCM68K.X", f"{T}/native/VBCCM68K.X"),
        ("HELLO.C", f"{T}/target/hello.c"),
        ("X68K", f"{T}/vctest/x68k.cfg.txt"),
    ],
    "vcB.xdf": [
        ("VASMM68K.X", f"{T}/native/VASMM68K.X"),
        ("VLINK.X", f"{T}/native/VLINK.X"),
        ("STARTUP.O", f"{T}/targets/x68k/startup.o"),
        ("DOSGLUE.O", f"{T}/targets/x68k/dosglue.o"),
        ("MINILIB.O", f"{T}/targets/x68k/minilib.o"),
        ("VC.LIB", f"{T}/targets/x68k/vc.lib"),
        ("RM.X", f"{T}/vctest/rm.x"),
    ],
}

DELETE_DIRS = ["BIN", "BASIC2", "ETC", "HIS", "SYS"]
MIN_CONFIG = (b"FILES     = 30\r\nBUFFERS   = 20 1024\r\nLASTDRIVE = Z:\r\n"
              b"KEY       = \\KEY.SYS\r\nUSKCG     = \\USKCG.SYS\r\n"
              b"BELL      = \\BEEP.SYS\r\n\x1a")
MIN_AUTOEXEC = b"ECHO OFF\r\nPATH A:\\;B:\\\r\n\x1a"

def build(dst, files):
    img = bytearray(open(SRC, "rb").read())
    FAT1, FAT2, ROOT, DATA = 1 * SECT, 3 * SECT, 5 * SECT, 11 * SECT
    MAX_CLUSTER = 2 + (1232 - 11) - 1

    def fat_get(off, n):
        o = off + n + n // 2
        v = img[o] | (img[o + 1] << 8)
        return (v >> 4) if (n & 1) else (v & 0xFFF)

    def fat_set(off, n, val):
        o = off + n + n // 2
        v = img[o] | (img[o + 1] << 8)
        v = (v & 0x000F) | (val << 4) if (n & 1) else (v & 0xF000) | val
        img[o] = v & 0xFF; img[o + 1] = (v >> 8) & 0xFF

    def alloc_chain(nclus):
        chain, n = [], 2
        while len(chain) < nclus:
            if n > MAX_CLUSTER:
                raise RuntimeError("disk full")
            if fat_get(FAT1, n) == 0:
                chain.append(n)
            n += 1
        for i, c in enumerate(chain):
            nxt = chain[i + 1] if i + 1 < len(chain) else 0xFFF
            fat_set(FAT1, c, nxt); fat_set(FAT2, c, nxt)
        return chain

    def root_slot():
        for i in range(192):
            if img[ROOT + i * 32] in (0x00, 0xE5):
                return ROOT + i * 32
        raise RuntimeError("root full")

    def chain_of(clus):
        out = []
        while 2 <= clus < 0xFF8:
            out.append(clus)
            clus = fat_get(FAT1, clus)
        return out

    def free_chain(clus):
        for c in chain_of(clus):
            fat_set(FAT1, c, 0); fat_set(FAT2, c, 0)

    def find_root(name):
        for i in range(192):
            e = ROOT + i * 32
            if img[e:e + 8].decode("ascii", "replace").strip() == name:
                return e
        return None

    # Slim: delete unneeded utility directories and their contents.
    for dname in DELETE_DIRS:
        e = find_root(dname)
        if e is None:
            continue
        dclus = struct.unpack_from("<H", img, e + 26)[0]
        for c in chain_of(dclus):
            base = DATA + (c - 2) * SECT
            for j in range(SECT // 32):
                fe = base + j * 32
                if img[fe] == 0x00:
                    break
                if img[fe] == 0xE5 or img[fe] == 0x2E:  # deleted or . / ..
                    continue
                fclus = struct.unpack_from("<H", img, fe + 26)[0]
                if fclus:
                    free_chain(fclus)
        free_chain(dclus)
        img[e] = 0xE5
        print(f"  deleted dir {dname}")

    # Minimal CONFIG.SYS / AUTOEXEC.BAT in place (same first cluster).
    for name, body in (("CONFIG", MIN_CONFIG), ("AUTOEXEC", MIN_AUTOEXEC)):
        e = find_root(name)
        assert e is not None, name
        clus = struct.unpack_from("<H", img, e + 26)[0]
        off = DATA + (clus - 2) * SECT
        img[off:off + SECT] = body + bytes(SECT - len(body))
        struct.pack_into("<I", img, e + 28, len(body))
        print(f"  {name} replaced ({len(body)} bytes)")

    for name, path in files:
        data = open(path, "rb").read()
        nclus = max(1, (len(data) + SECT - 1) // SECT)
        chain = alloc_chain(nclus)
        for i, c in enumerate(chain):
            off = DATA + (c - 2) * SECT
            chunk = data[i * SECT:(i + 1) * SECT]
            img[off:off + SECT] = chunk + bytes(SECT - len(chunk))
        if "." in name:
            base, ext = name.split(".")
        else:
            base, ext = name, ""
        assert len(base) <= 8 and len(ext) <= 3, name
        e = bytearray(32)
        e[0:8] = base.encode().ljust(8, b" ")
        e[8:11] = ext.encode().ljust(3, b" ")
        e[11] = 0x20
        struct.pack_into("<H", e, 26, chain[0])
        struct.pack_into("<I", e, 28, len(data))
        slot = root_slot()
        img[slot:slot + 32] = e
        print(f"  {name}: {len(data)} bytes, {len(chain)} clusters")

    os.makedirs(OUTDIR, exist_ok=True)
    out = os.path.join(OUTDIR, dst)
    open(out, "wb").write(img)
    assert len(img) == 1261568, len(img)
    print(f"wrote {out} {len(img)} bytes")

for name, files in DISKS.items():
    print(name)
    build(name, files)
