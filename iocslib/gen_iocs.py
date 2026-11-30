#!/usr/bin/env python3
"""Generate vbcc IOCS wrappers from elf2x68k's iocs_inline.h (ground truth).

Emits:
  iocswrap.s  - vasm source, one wrapper per IOCS call (vbcc stack ABI)
  iocs.h      - C header: struct defs (from x68k/iocs.h) + prototypes

vbcc ABI: args are long slots on the stack, 4(sp)=arg1, 8(sp)=arg2, ...;
return value in d0. Callee-saved regs (d2-d7/a2-a6) that a wrapper loads
with arguments are saved/restored around the trap (output stores through
pointer args happen before the restore).
"""
import re

SRC = "/home/hatch/workspace/tools/m68k-xelf/m68k-elf/include/x68k/iocs_inline.h"
STRUCTSRC = "/home/hatch/workspace/tools/m68k-xelf/m68k-elf/include/x68k/iocs.h"
OUTS = "/home/hatch/workspace/tools/vbcc-x68k/iocslib/iocswrap.s"
OUTH = "/home/hatch/workspace/tools/vbcc-x68k/iocslib/iocs.h"

text = open(SRC).read()

block_re = re.compile(
    r"/\*\s*(0x[0-9a-fA-F]+)\s+(_[A-Z0-9_]+):[^\n]*\*/\n"
    r"(?:/\* args:[^\n]*\*/\n)?"
    r"static __inline__ ([^{]+?) _iocs_([a-z0-9_]+)\(([^)]*)\) \{\n"
    r"(.*?)\n\}",
    re.S,
)

CALLEE_SAVED = {"d2", "d3", "d4", "d5", "d6", "d7",
                "a2", "a3", "a4", "a5", "a6"}

def reglist(regs):
    ds = sorted([r for r in regs if r[0] == "d"], key=lambda r: int(r[1]))
    as_ = sorted([r for r in regs if r[0] == "a"], key=lambda r: int(r[1]))
    parts = []
    for group in (ds, as_):
        if not group:
            continue
        start = prev = int(group[0][1])
        letter = group[0][0]
        for r in group[1:]:
            n = int(r[1])
            if n == prev + 1:
                prev = n
                continue
            parts.append(f"{letter}{start}" if start == prev else f"{letter}{start}-{letter}{prev}")
            start = prev = n
        parts.append(f"{letter}{start}" if start == prev else f"{letter}{start}-{letter}{prev}")
    return "/".join(parts)

# ---- register-value expression model -------------------------------------
# Each non-d0 register gets a build plan:
#   ("plain", param)                      move.l slot,r
#   ("or",    [(param, mask), ...])       p0 | (p1 & mask) | ...
#   ("pack",  [(src, mask, shift), ...])  word/byte packing via |= terms;
#                                         src is a param name or "#const"
# plus post-trap stores: [(param, reg)]

STORE_RE = re.compile(r"\*\s*(?:\(int \*\))?\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(?:\(int\)\s*)?_([da][0-9])")

def parse_reg_body(body, params):
    """Return (plans, stores, cond_stores, used_params) or raise ValueError."""
    plans = {}
    stores = []
    cond_stores = []
    used = set()
    # extract conditional store blocks: if (_d0 == 0) { *p = _rN; ... }
    def grab_cond(m):
        for sm in STORE_RE.finditer(m.group(1)):
            cond_stores.append((sm.group(1), sm.group(2)))
            used.add(sm.group(1))
        return ""
    body = re.sub(r"if\s*\(_d0 == 0\)\s*\{([^}]*)\}", grab_cond, body)
    # statements in order
    for stmt in body.split(";"):
        stmt = stmt.strip()
        if not stmt:
            continue
        m = re.match(r"register\s+\S+(?:\s*\*)?\s*_([da][0-9])\s+__asm__\(\"[da][0-9]\"\)\s*(?:=\s*(.*))?$", stmt, re.S)
        if m:
            reg, init = m.group(1), m.group(2)
            if reg == "d0":
                continue
            if init is None:
                continue  # output-only register
            init = init.strip()
            pm = re.match(r"\(\s*(?:int|void\s*\*|const void\s*\*|unsigned int)\s*\)\s*([A-Za-z_][A-Za-z0-9_]*)$", init)
            if pm:
                plans[reg] = ("plain", pm.group(1))
                used.add(pm.group(1))
                continue
            if init == "0":
                plans[reg] = ("pack", [])
                continue
            if re.match(r"^-?\d+$", init):
                plans[reg] = ("const", int(init))
                continue
            om = re.match(r"\(\s*\(int\)\s*([A-Za-z_][A-Za-z0-9_]*)\s*\|\s*\(\s*\(int\)\s*([A-Za-z_][A-Za-z0-9_]*)\s*&\s*(0x[0-9a-fA-F]+)\s*\)\s*\)$", init)
            if om:
                plans[reg] = ("or", [(om.group(1), None), (om.group(2), int(om.group(3), 16))])
                used.add(om.group(1)); used.add(om.group(2))
                continue
            raise ValueError(f"init form: {init!r}")
            continue
        m = re.match(r"_([da][0-9])\s*\|=\s*(.*)$", stmt, re.S)
        if m:
            reg, expr = m.group(1), m.group(2).strip()
            if reg not in plans or plans[reg][0] != "pack":
                raise ValueError(f"|= without pack init: {stmt!r}")
            flat = re.sub(r"\s+", " ", re.sub(r"[()]", " ", expr)).strip()
            tm = re.match(r"^int\s+([A-Za-z_][A-Za-z0-9_]*|\d+)\s*&\s*(0x[0-9a-fA-F]+)\s*(?:<<\s*(\d+))?$", flat)
            if tm:
                if tm.group(1).isdigit():
                    src = "#" + tm.group(1)
                else:
                    src = tm.group(1)
                    used.add(src)
                mask, shift = int(tm.group(2), 16), int(tm.group(3) or 0)
            else:
                raise ValueError(f"|= form: {expr!r}")
            plans[reg][1].append((src, mask, shift))
            continue
        sm = re.match(r"^\*\s*(?:\(int \*\))?\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(?:\(int\)\s*)?_([da][0-9])$", stmt)
        if sm:
            stores.append((sm.group(1), sm.group(2)))
            used.add(sm.group(1))
            continue
        if stmt.startswith("__asm__") or stmt.startswith("return"):
            continue
        raise ValueError(f"statement: {stmt!r}")
    return plans, stores, cond_stores, used

def emit_pack(reg, terms, slot):
    """Emit code building reg from pack terms. slot(param)->offset string."""
    terms = sorted(terms, key=lambda t: -t[2])
    out = [f"\tclr.l\t{reg}"]
    if not terms:
        return out
    maxshift = terms[0][2]
    if maxshift == 16:
        src, mask, _ = terms[0]
        if src.startswith("#"):
            raise ValueError("const in hi word")
        out.append(f"\tmove.w\t{slot(src)+2}(a7),{reg}")
        out.append(f"\tswap\t{reg}")
        for src, mask, shift in terms[1:]:
            if shift != 0:
                raise ValueError("pack shift pattern")
            if src.startswith("#"):
                out.append(f"\tori.l\t#{int(src[1:]) & mask},{reg}")
            else:
                out.append(f"\tmove.w\t{slot(src)+2}(a7),{reg}")
    elif maxshift == 8:
        src, mask, _ = terms[0]
        if src.startswith("#"):
            out.append(f"\tmove.l\t#{int(src[1:]) & mask},{reg}")
            out.append(f"\tlsl.l\t#8,{reg}")
        else:
            out.append(f"\tmove.b\t{slot(src)+3}(a7),{reg}")
            out.append(f"\tlsl.w\t#8,{reg}")
        for src, mask, shift in terms[1:]:
            if shift != 0:
                raise ValueError("pack shift pattern")
            if src.startswith("#"):
                out.append(f"\tori.l\t#{int(src[1:]) & mask},{reg}")
            else:
                out.append(f"\tmove.b\t{slot(src)+3}(a7),{reg}")
    elif maxshift == 0 and len(terms) == 1:
        src, mask, _ = terms[0]
        if src.startswith("#"):
            out.append(f"\tmove.l\t#{int(src[1:]) & mask},{reg}")
        else:
            out.append(f"\tmove.l\t{slot(src)}(a7),{reg}")
            if mask != 0xFFFFFFFF:
                out.append(f"\tandi.l\t#{mask},{reg}")
    else:
        raise ValueError(f"pack pattern {terms}")
    return out

class Slot:
    def __init__(self, offsets):
        self.offsets = offsets
    def __call__(self, param):
        return self.offsets[param]

def _special_b_curmod(num, params):
    s = "__iocs_b_curmod"
    return ["\tpublic\t" + s, f"; void _iocs_b_curmod(int mode)  IOCS {num:#04x} (special: conditional trap)", s,
            "\tmove.l\t4(a7),d1",
            "\tcmp.l\t#1,d1",
            f"\tbhi.s\t{s}_sk",
            f"\tmove.l\t#{num},d0",
            "\ttrap\t#15",
            f"{s}_sk",
            "\trts", ""]

def _special_b_scroll(num, params):
    s = "__iocs_b_scroll"
    return ["\tpublic\t" + s, f"; void _iocs_b_scroll(int mode)  IOCS {num:#04x} (special: d1=clamp)", s,
            "\tmovem.l\td2,-(a7)",
            "\tmove.l\t8(a7),d2",
            "\tmove.l\td2,d1",
            "\tcmp.l\t#16,d1",
            f"\tbhs.s\t{s}_ok",
            "\tmove.l\t#16,d1",
            f"{s}_ok",
            f"\tmove.l\t#{num},d0",
            "\ttrap\t#15",
            "\tmovem.l\t(a7)+,d2",
            "\trts", ""]

def _special_cache_md(num, params):
    s = "__iocs_cache_md"
    return ["\tpublic\t" + s, f"; int _iocs_cache_md(int mode)  IOCS {num:#04x} (special: d1 switch)", s,
            "\tmovem.l\td2,-(a7)",
            "\tmove.l\t8(a7),d2",
            "\tmove.l\t#4,d1",
            "\tcmp.l\t#-1,d2",
            f"\tbne.s\t{s}_n1",
            "\tmove.l\t#3,d1",
            f"\tbra.s\t{s}_go",
            f"{s}_n1",
            "\tcmp.l\t#-2,d2",
            f"\tbne.s\t{s}_go",
            "\tmove.l\t#2,d1",
            f"{s}_go",
            f"\tmove.l\t#{num},d0",
            "\ttrap\t#15",
            "\tmovem.l\t(a7)+,d2",
            "\trts", ""]

def _special_b_curpat(num, params):
    s = "__iocs_b_curpat"
    return ["\tpublic\t" + s, f"; void _iocs_b_curpat(int parttern)  IOCS {num:#04x} (special: conditional trap)", s,
            "\tmovem.l\td2,-(a7)",
            "\tmove.l\t8(a7),d2",
            "\tmove.l\t#2,d1",
            "\ttst.l\td2",
            f"\tbeq.s\t{s}_sk",
            f"\tmove.l\t#{num},d0",
            "\ttrap\t#15",
            f"{s}_sk",
            "\tmovem.l\t(a7)+,d2",
            "\trts", ""]

def _special_b_super(num, params):
    # B_SUPER switches stacks: SP must be saved in A0 across the trap and
    # restored after, exactly as libx68k's inline asm does. A naive wrapper
    # executes rts on the supervisor stack and crashes (measured on ix68k:
    # Human68k abort dialog, SR=$0008).
    s = "__iocs_b_super"
    return ["\tpublic\t" + s, f"; int _iocs_b_super(int ssp_or_zero)  IOCS {num:#04x} (special: SP save/restore)", s,
            "\tmove.l\t4(a7),a1",
            "\tmovea.l\ta7,a0",
            f"\tmove.l\t#{num},d0",
            "\ttrap\t#15",
            "\tmovea.l\ta0,a7",
            "\trts", ""]

SPECIALS = {
    "_iocs_b_curmod": _special_b_curmod,
    "_iocs_b_scroll": _special_b_scroll,
    "_iocs_cache_md": _special_cache_md,
    "_iocs_b_curpat": _special_b_curpat,
    "_iocs_b_super": _special_b_super,
}

generated, skipped = [], []
asm = ["; iocswrap.s - GENERATED by gen_iocs.py from elf2x68k iocs_inline.h",
       "; vbcc ABI wrappers for X68000 IOCS calls (TRAP #15).",
       '\tsection\t"CODE",code', ""]
protos = []

for m in block_re.finditer(text):
    num = int(m.group(1), 16)
    ret = m.group(3).strip()
    name = "_iocs_" + m.group(4)
    params_raw = m.group(5).strip()
    body = m.group(6)

    params = []
    if params_raw and params_raw != "void":
        for p in params_raw.split(","):
            p = p.strip()
            pname = re.search(r"([A-Za-z_][A-Za-z0-9_]*)\s*$", p).group(1)
            params.append(pname)

    if ret.startswith("struct"):
        skipped.append((name, "struct return"))
        continue
    if name in SPECIALS:
        asm += SPECIALS[name](num, params)
        protos.append(f"{ret} {name}({params_raw});")
        generated.append(name)
        continue
    try:
        plans, stores, cond_stores, used = parse_reg_body(body, params)
    except ValueError as e:
        skipped.append((name, str(e)))
        continue
    if set(params) != used:
        skipped.append((name, f"param mismatch sig={params} used={sorted(used)}"))
        continue

    argregs = list(plans.keys())
    save = sorted([r for r in argregs if r in CALLEE_SAVED],
                  key=lambda r: (r[0], int(r[1])))
    base = 4 + 4 * len(save)
    offsets = {pn: base + 4 * i for i, pn in enumerate(params)}
    slot = Slot(offsets)

    sym = "_" + name
    lines = [f"\tpublic\t{sym}",
             f"; {ret} {name}({params_raw})  IOCS {num:#04x}",
             sym]
    if save:
        lines.append(f"\tmovem.l\t{reglist(save)},-(a7)")
    for reg in sorted(plans, key=lambda r: (r[0], int(r[1]))):
        kind, data = plans[reg]
        if kind == "plain":
            lines.append(f"\tmove.l\t{offsets[data]}(a7),{reg}")
        elif kind == "const":
            lines.append(f"\tmove.l\t#{data},{reg}")
        elif kind == "or":
            (p0, _), (p1, mask) = data
            lines.append(f"\tmove.l\t{offsets[p1]}(a7),-(a7)")
            lines.append(f"\tandi.l\t#{mask},(a7)")
            lines.append(f"\tmove.l\t{offsets[p0]+4}(a7),{reg}")
            lines.append(f"\tor.l\t(a7)+,{reg}")
        elif kind == "pack":
            try:
                lines += emit_pack(reg, data, slot)
            except ValueError as e:
                lines = None
                skipped.append((name, str(e)))
                break
    if lines is None:
        continue
    lines.append(f"\tmove.l\t#{num},d0")
    lines.append("\ttrap\t#15")
    for pn, reg in stores:
        lines.append(f"\tmove.l\t{offsets[pn]}(a7),a0")
        lines.append(f"\tmove.l\t{reg},(a0)")
    if cond_stores:
        lbl = f"{sym}_cs"
        lines.append("\ttst.l\td0")
        lines.append(f"\tbne.s\t{lbl}")
        for pn, reg in cond_stores:
            lines.append(f"\tmove.l\t{offsets[pn]}(a7),a0")
            lines.append(f"\tmove.l\t{reg},(a0)")
        lines.append(f"{lbl}")
    if save:
        lines.append(f"\tmovem.l\t(a7)+,{reglist(save)}")
    lines.append("\trts")
    lines.append("")
    asm += lines
    protos.append(f"{ret} {name}({params_raw});")
    generated.append(name)

stext = open(STRUCTSRC).read()
stext = stext.replace(" __attribute__((__packed__,__aligned__(2)))", "")
structs = re.findall(r"struct iocs_[a-z0-9_]+ \{.*?\};", stext, re.S)
assert len(structs) == 25 and all("__attribute__" not in s for s in structs), len(structs)

hdr = ["/* iocs.h - GENERATED by gen_iocs.py. IOCS call prototypes for vbcc.",
       "   Struct layouts and call numbers/register assignments follow",
       "   elf2x68k's libx68k (generated there from iocscall.csv). */",
       "#ifndef _VBCC_IOCS_H_",
       "#define _VBCC_IOCS_H_",
       "",
       "typedef unsigned short iocs_color_t;",
       ""]
hdr += structs
hdr.append("")
hdr += protos
hdr.append("")
hdr.append("#endif")
open(OUTH, "w").write("\n".join(hdr) + "\n")
open(OUTS, "w").write("\n".join(asm) + "\n")

print(f"generated: {len(generated)}")
print(f"skipped: {skipped}")
