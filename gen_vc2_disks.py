#!/usr/bin/env python3
"""Build the PDClib native-verification floppies for WebX68k.
pdA.xdf (A:): VBCCM68K.X + PDTEST.C            (bootable, Human68k 3.02 base)
pdB.xdf (B:): VASMM68K.X + PDINC\\ headers (incl. PDINC\\PDCLIB\\)
pdC.xdf (B:): VLINK.X + STARTUPP.O + DOSWRAP.O + PDCLIB.A + VC.LIB + MSOFT.LIB
Same XDF geometry/method as gen_tool_disks.py, plus FAT subdirectory support.
"""
import struct, os, glob

SRC = os.path.expanduser("~/workspace/tools/WebX68k/public/system/human302.xdf")
T = os.path.expanduser("~/workspace/tools/vbcc-x68k")
OUTDIR = os.path.join(T, "disks")
SECT = 1024
INC = os.path.join(T, "targets/x68kpd/include")

RENAME = {
    "_PDCLIB_config.h": "PDCCFG.H",
    "_PDCLIB_defguard.h": "PDDEF.H",
    "_PDCLIB_glue.h": "PDGLUE.H",
    "_PDCLIB_internal.h": "PDINT.H",
    "_PDCLIB_lib_ext1.h": "PDLEX.H",
    "_PDCLIB_platform_errno.h": "PDPERR.H",
    "_PDCLIB_platform_fcntl.h": "PDPFC.H",
    "_PDCLIB_print.h": "PDPRT.H",
    "_PDCLIB_tzcode.h": "PDTZ.H",
    "stdnoreturn.h": "STDNORET.H",
}

def stage_headers():
    """Copy the include tree to disks/stage83 with 8.3-safe names and
    rewritten internal include references (Human68k FAT is 8.3)."""
    import shutil
    stage = os.path.join(T, "disks", "stage83")
    shutil.rmtree(stage, ignore_errors=True)
    os.makedirs(os.path.join(stage, "pdclib"))
    files = []
    for src in glob.glob(os.path.join(INC, "*.h")) + glob.glob(os.path.join(INC, "pdclib", "*.h")):
        name = os.path.basename(src)
        dstname = RENAME.get(name, name.upper())
        dst = os.path.join(stage, "pdclib", dstname) if src.startswith(os.path.join(INC, "pdclib")) else os.path.join(stage, dstname)
        data = open(src, "rb").read()
        for old, new in RENAME.items():
            data = data.replace(old.encode(), new.encode())
        open(dst, "wb").write(data)
        files.append(dst)
    return stage

def hdr_list(d):
    out = []
    for p in sorted(glob.glob(os.path.join(d, "*.h"))) + sorted(glob.glob(os.path.join(d, "*.H"))):
        out.append((os.path.basename(p).upper(), p))
    return out

DISKS = {
    "vc2A.xdf": [
        ("@NOHUMAN", None),
        ("VC.X", f"{T}/native/VC.X"),
        ("VBCCM68K.X", f"{T}/native/VBCCM68K.X"),
        ("PDTEST.C", f"{T}/target/pdtest.c"),
        ("X68KPD", f"{T}/vctest/x68kpd.cfg.txt"),
        ("SUPPORT.O", f"{T}/pdclib-build/support_all.o"),
    ],
    "vc2B.xdf": [
        ("VASMM68K.X", f"{T}/native/VASMM68K.X"),
        ("VLINK.X", f"{T}/native/VLINK.X"),
        ("RM.X", f"{T}/vctest/rm.x"),
        ("STARTUPP.O", f"{T}/targets/x68kpd/startup_pdclib.o"),
        ("DOSWRAP.O", f"{T}/targets/x68kpd/doswrap.o"),
        ("@HEADERS_MIN", None),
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

    def dir_entry(name, attr, clus, size):
        e = bytearray(32)
        if name in (".", ".."):
            e[0:11] = name.encode().ljust(11, b" ")
        else:
            if "." in name:
                base, ext = name.split(".")
            else:
                base, ext = name, ""
            assert len(base) <= 8 and len(ext) <= 3, name
            e[0:8] = base.encode().ljust(8, b" ")
            e[8:11] = ext.encode().ljust(3, b" ")
        e[11] = attr
        e[22:26] = bytes((0x00, 0x60, 0xA7, 0x1C))  # stock-like timestamp
        struct.pack_into("<H", e, 26, clus)
        struct.pack_into("<I", e, 28, size)
        return e

    def write_file_data(data):
        nclus = max(1, (len(data) + SECT - 1) // SECT)
        chain = alloc_chain(nclus)
        for i, c in enumerate(chain):
            off = DATA + (c - 2) * SECT
            chunk = data[i * SECT:(i + 1) * SECT]
            img[off:off + SECT] = chunk + bytes(SECT - len(chunk))
        return chain[0]

    def add_to_dir(dir_cluster, name, path):
        data = open(path, "rb").read()
        first = write_file_data(data)
        base = DATA + (dir_cluster - 2) * SECT
        for j in range(SECT // 32):
            fe = base + j * 32
            if img[fe] == 0x00:
                img[fe:fe + 32] = dir_entry(name, 0x20, first, len(data))
                return
        raise RuntimeError("dir full")

    def make_dir(parent_cluster, name, self_parent):
        chain = alloc_chain(1)
        clus = chain[0]
        base = DATA + (clus - 2) * SECT
        img[base:base + SECT] = bytes(SECT)
        img[base:base + 32] = dir_entry(".", 0x10, clus, 0)
        img[base + 32:base + 64] = dir_entry("..", 0x10, self_parent, 0)
        return clus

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
                if img[fe] == 0xE5 or img[fe] == 0x2E:
                    continue
                fclus = struct.unpack_from("<H", img, fe + 26)[0]
                if fclus:
                    free_chain(fclus)
        free_chain(dclus)
        img[e] = 0xE5
        print(f"  deleted dir {dname}")

    for name, body in (("CONFIG", MIN_CONFIG), ("AUTOEXEC", MIN_AUTOEXEC)):
        e = find_root(name)
        assert e is not None, name
        clus = struct.unpack_from("<H", img, e + 26)[0]
        off = DATA + (clus - 2) * SECT
        img[off:off + SECT] = body + bytes(SECT - len(body))
        struct.pack_into("<I", img, e + 28, len(body))
        print(f"  {name} replaced ({len(body)} bytes)")

    pdinc_cluster = None
    for name, path in files:
        if name == "@NOHUMAN":
            e = find_root("HUMAN")
            assert e is not None
            clus = struct.unpack_from("<H", img, e + 26)[0]
            free_chain(clus)
            img[e] = 0xE5
            print("  HUMAN.SYS deleted (swap-in disk, never boots)")
            continue
        if name == "@HEADERS_MIN":
            stage = os.path.join(T, "disks", "stage83")
            for hname in ("LIMITS.H", "STDIO.H", "STDLIB.H", "STRING.H"):
                data = open(os.path.join(stage, hname), "rb").read()
                first = write_file_data(data)
                e = root_slot()
                img[e:e + 32] = dir_entry(hname, 0x20, first, len(data))
            pdinc_cluster = make_dir(0, "PDCLIB", 0)
            e = root_slot()
            img[e:e + 32] = dir_entry("PDCLIB", 0x10, pdinc_cluster, 0)
            for hname in ("PDCCFG.H", "PDINT.H", "PDLEX.H"):
                add_to_dir(pdinc_cluster, hname, os.path.join(stage, "pdclib", hname))
            print("  trimmed headers in root + PDCLIB dir")
            continue
        if name == "@HEADERS":
            stage = stage_headers()
            for hname, hpath in hdr_list(stage):
                data = open(hpath, "rb").read()
                first = write_file_data(data)
                e = root_slot()
                img[e:e + 32] = dir_entry(hname, 0x20, first, len(data))
            pdinc_cluster = make_dir(0, "PDCLIB", 0)
            e = root_slot()
            img[e:e + 32] = dir_entry("PDCLIB", 0x10, pdinc_cluster, 0)
            for hname, hpath in hdr_list(os.path.join(stage, "pdclib")):
                add_to_dir(pdinc_cluster, hname, hpath)
            print(f"  headers in root, PDCLIB dir at cluster {pdinc_cluster}")
            pdinc_cluster = None
            continue
        data = open(path, "rb").read()
        first = write_file_data(data)
        e = root_slot()
        img[e:e + 32] = dir_entry(name, 0x20, first, len(data))
        print(f"  {name} ({len(data)} bytes) cluster {first}")


    assert len(img) == 1261568, len(img)
    open(dst, "wb").write(img)
    print(f"wrote {dst} ({len(img)} bytes)")


os.makedirs(OUTDIR, exist_ok=True)
for fname, files in DISKS.items():
    print(f"== {fname}")
    build(os.path.join(OUTDIR, fname), files)
