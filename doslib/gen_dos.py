#!/usr/bin/env python3
"""Generate vbcc-ABI wrappers + C header for Human68k DOS calls.

Source of truth: elf2x68k libx68k's x68k/dos_inline.h (generated there
from doscall.csv).  Each inline function pushes its arguments onto the
stack (DOS stack layout), executes the DOS call word (.short 0xffXX),
and cleans up.  The vbcc wrapper replays the exact same push sequence,
sourcing each argument from the vbcc stack frame (all args arrive as
long slots; word/byte arguments are taken from the low end of the
slot, big-endian), then executes the same call word.

Special patterns found in the census of all 187 functions:
  - constant word pushes (sub-function codes: KFLUSH/C_/K_/IOCTRL/...)
  - byte-packed word built in d1            (_dos_drvctrl)
  - word param ORed with a constant in d1   (fnckeyst, malloc0, s_malloc0)
  - long param with bit 31 set in d1        (fatchk2, exfiles, exnfiles,
                                             diskred2, diskwrt2)
  - movem save/restore around EXEC calls    (loadexec, load, execonly,
                                             exec2): the child program
                                             trashes registers, so the
                                             wrapper preserves the vbcc
                                             callee-saved set d2-d7/a2-a6
  - _dos_super: DOS SUPER switches stacks; SP is saved in a1 across
    the call and restored after, exactly as in libx68k.
  - _dos_super_jsr: full register-image call; hand-transcribed.
Functions with no stack cleanup in the original (_dos_exit, _dos_exit2,
_dos_keeppr) never return; the wrapper still emits the cleanup + rts
as dead code to stay uniform.
"""
import re, sys

XELF = '/home/hatch/workspace/tools/m68k-xelf/m68k-elf/include/x68k'
inline_src = open(f'{XELF}/dos_inline.h').read()
dos_h = open(f'{XELF}/dos.h').read()
proto_h = open(f'{XELF}/dos_proto.h').read()

blocks = re.findall(
    r'(?:__attribute__\(\(__noreturn__\)\)\s*\n)?static __inline__.*?\n\}\n',
    inline_src, re.S)
assert len(blocks) == 187, len(blocks)

def parse_params(decl):
    """decl: 'RET _dos_name(TYPE a, TYPE b)' -> [(type, name), ...]"""
    inner = decl[decl.index('(') + 1:decl.rindex(')')].strip()
    if inner in ('', 'void'):
        return []
    parts, depth, cur = [], 0, ''
    for ch in inner:
        if ch == ',' and depth == 0:
            parts.append(cur); cur = ''
            continue
        if ch in '([': depth += 1
        if ch in ')]': depth -= 1
        cur += ch
    parts.append(cur)
    out = []
    for p in parts:
        p = p.strip()
        m = re.search(r'\(\s*\*\s*(\w+)\s*\)', p)  # function pointer
        if m:
            out.append((p, m.group(1))); continue
        m = re.search(r'(\w+)\s*$', p)
        out.append((p[:m.start()].strip(), m.group(1)))
    return out

def asm_lines(block):
    m = re.search(r'__asm__ __volatile__ \(\s*((?:"[^"]*"\s*)+)', block, re.S)
    body = ''
    for s in re.findall(r'"([^"]*)"', m.group(1)):
        body += s.replace('\\n\\t', '\n').replace('\\n', '\n')
    return [l.strip() for l in body.split('\n') if l.strip()]

SPECIALS = {'_dos_super', '_dos_super_jsr'}
NORETURN_NO_CLEAN = {'_dos_exit', '_dos_exit2', '_dos_keeppr'}

wrappers = []
report = []
for b in blocks:
    decl = re.search(r'static __inline__\s+(.*?)\s*\{', b, re.S).group(1)
    name = re.search(r'(_dos_\w+)\s*\(', decl).group(1)
    if name in SPECIALS:
        continue
    params = parse_params(decl)
    slot = {pname: i for i, (ptype, pname) in enumerate(params)}
    lines = asm_lines(b)
    out = []
    pushed = 0
    cleanup = None
    movem = False
    used_params = False
    i = 0
    def slotref(pname, kind):
        idx = slot[pname]
        base = 4 + 4 * idx
        return {'l': f'{base}(a0)', 'w': f'{base + 2}(a0)',
                'b': f'{base + 3}(a0)'}[kind]
    while i < len(lines):
        l = lines[i]
        m = re.fullmatch(r'move\.w %\[(\w+)\],%%sp@-', l)
        if m:
            out.append(f'\tmove.w\t{slotref(m.group(1), "w")},-(a7)')
            pushed += 2; used_params = True; i += 1; continue
        m = re.fullmatch(r'move\.l %\[(\w+)\],%%sp@-', l)
        if m:
            out.append(f'\tmove.l\t{slotref(m.group(1), "l")},-(a7)')
            pushed += 4; used_params = True; i += 1; continue
        m = re.fullmatch(r'move\.w #(\d+),%%sp@-', l)
        if m:
            out.append(f'\tmove.w\t#{m.group(1)},-(a7)')
            pushed += 2; i += 1; continue
        # d1 patterns (3-4 lines ending in a d1 push)
        m = re.fullmatch(r'move\.b %\[(\w+)\],%%d1', l)
        if m and i + 3 < len(lines) + 1:
            assert re.fullmatch(r'lsl\.w #8,%%d1', lines[i + 1]), (name, lines)
            m2 = re.fullmatch(r'move\.b %\[(\w+)\],%%d1', lines[i + 2])
            assert m2 and lines[i + 3] == 'move.w %%d1,%%sp@-', (name, lines)
            out.append(f'\tmove.b\t{slotref(m.group(1), "b")},d1')
            out.append('\tlsl.w\t#8,d1')
            out.append(f'\tmove.b\t{slotref(m2.group(1), "b")},d1')
            out.append('\tmove.w\td1,-(a7)')
            pushed += 2; used_params = True; i += 4; continue
        m = re.fullmatch(r'move\.w %\[(\w+)\],%%d1', l)
        if m:
            assert re.fullmatch(r'or\.w #\d+,%%d1', lines[i + 1]), (name, lines)
            assert lines[i + 2] == 'move.w %%d1,%%sp@-', (name, lines)
            k = re.search(r'#(\d+)', lines[i + 1]).group(1)
            out.append(f'\tmove.w\t{slotref(m.group(1), "w")},d1')
            out.append(f'\tori.w\t#{k},d1')
            out.append('\tmove.w\td1,-(a7)')
            pushed += 2; used_params = True; i += 3; continue
        m = re.fullmatch(r'move\.l %\[(\w+)\],%%d1', l)
        if m:
            assert lines[i + 1] == 'bset #31,%%d1', (name, lines)
            assert lines[i + 2] == 'move.l %%d1,%%sp@-', (name, lines)
            out.append(f'\tmove.l\t{slotref(m.group(1), "l")},d1')
            out.append('\tbset\t#31,d1')
            out.append('\tmove.l\td1,-(a7)')
            pushed += 4; used_params = True; i += 3; continue
        if l.startswith('movem.l %%d3/') and l.endswith(',%%sp@-'):
            movem = True; i += 1; continue
        if l.startswith('movem.l %%sp@+,'):
            i += 1; continue  # restore emitted by us, paired with movem
        m = re.fullmatch(r'\.short (0xff[0-9a-f]+)', l)
        if m:
            out.append(f'\tdc.w\t${m.group(1)[2:]}')
            i += 1; continue
        m = re.fullmatch(r'addq\.l #(\d+),%%sp', l) or \
            re.fullmatch(r'lea %%sp@\((\d+)\),%%sp', l)
        if m:
            cleanup = int(m.group(1)); i += 1; continue
        raise SystemExit(f'UNHANDLED {name}: {l!r} in {lines}')
    if cleanup is None:
        assert name in NORETURN_NO_CLEAN or pushed == 0, (name, pushed)
        cleanup = pushed
    assert cleanup == pushed, (name, pushed, cleanup)
    body = []
    if used_params:
        body.append('\tmovea.l\ta7,a0')
    if movem:
        body.append('\tmovem.l\td2-d7/a2-a6,-(a7)')
    body += out
    if cleanup:
        body.append(f'\tlea\t{cleanup}(a7),a7')
    if movem:
        body.append('\tmovem.l\t(a7)+,d2-d7/a2-a6')
    body.append('\trts')
    wrappers.append((name, body))
    report.append(f'{name}: pushed={pushed} cleanup={cleanup} movem={movem}')

SPECIAL_SRC = {
'_dos_super': [
    '\tmove.l\t4(a7),-(a7)',
    '\tmovea.l\ta7,a1',
    '\tdc.w\t$ff20',
    '\tmovea.l\ta1,a7',
    '\taddq.l\t#4,a7',
    '\trts',
],
'_dos_super_jsr': [
    '\tmovem.l\td2-d7/a2-a6,-(a7)',
    '\tmovea.l\t48(a7),a1\t; jobadr',
    '\tmovea.l\t52(a7),a0\t; inregs',
    '\tmovea.l\t56(a7),a2\t; outregs',
    '\tmove.l\ta6,-(a7)',
    '\tmove.l\ta2,-(a7)',
    '\tmove.l\ta1,-(a7)',
    '\tmovem.l\t(a0),d0-d7/a0-a6',
    '\tdc.w\t$fff6',
    '\tmove.l\ta6,(a7)',
    '\tmove.l\t4(a7),a6',
    '\tmove.l\t(a7)+,56(a6)',
    '\tmovem.l\td0-d7/a0-a5,(a6)',
    '\taddq.l\t#4,a7',
    '\tmove.l\t(a7)+,a6',
    '\tmovem.l\t(a7)+,d2-d7/a2-a6',
    '\trts',
],
}
for nm, body in SPECIAL_SRC.items():
    wrappers.append((nm, body))
    report.append(f'{nm}: SPECIAL (hand-transcribed)')

# ---- prototypes: taken from the inline declarations themselves (the
# wrapper slot layout is derived from them, so they are the single
# source of truth); cross-check the name order against dos_proto.h.
proto_lines = []
for b in blocks:
    decl = re.search(r'static __inline__\s+(.*?)\s*\{', b, re.S).group(1)
    decl = re.sub(r'\s+', ' ', decl).strip()
    proto_lines.append(decl + ';')
proto_names = []
for pl in proto_lines:
    nm = re.search(r'(_dos_\w+)\s*\(', pl).group(1)
    inner = pl[pl.index('(') + 1:pl.rindex(')')]
    names = []
    if inner.strip() not in ('', 'void'):
        for part in inner.split(','):
            mm = re.search(r'\(\s*\*\s*(\w+)\s*\)', part) or \
                 re.search(r'(\w+)\s*$', part.strip())
            names.append(mm.group(1))
    proto_names.append((nm, names))
ref = {}
for line in proto_h.splitlines():
    line = re.sub(r'\s*__attribute__\(\(.*\)\)', '', line)
    m = re.match(r'.*?(_dos_\w+)\s*\((.*?)\)\s*;', line)
    if m:
        inner = m.group(2)
        names = []
        if inner.strip() not in ('', 'void'):
            for part in inner.split(','):
                mm = re.search(r'\(\s*\*\s*(\w+)\s*\)', part) or \
                     re.search(r'(\w+)\s*$', part.strip())
                names.append(mm.group(1))
        ref[m.group(1)] = names
for nm, names in proto_names:
    assert ref.get(nm) == names, (nm, names, ref.get(nm))
assert len(proto_names) == 187

wrappers.sort(key=lambda t: t[0])
with open('/home/hatch/workspace/tools/vbcc-x68k/doslib/doslib.s', 'w') as f:
    f.write('; Human68k DOS call wrappers for vbcc (vbcc stack ABI).\n')
    f.write('; Generated by gen_dos.py from elf2x68k libx68k dos_inline.h.\n')
    f.write('; Args: long slots on the stack, 4(a7)=arg1 ...; result in d0.\n')
    f.write('; Each wrapper is exported under two symbols: __dos_* (what vbcc\n')
    f.write('; emits for C calls to _dos_*) and _dos_* (what vbcc emits for C\n')
    f.write('; calls to dos_* -- the form PDClib glue uses, ex-doswrap.o).\n')
    f.write('\tsection\t"CODE",code\n')
    for nm, body in wrappers:
        f.write(f'\n\tpublic\t_{nm}\n\tpublic\t{nm}\n_{nm}:\n{nm}:\n')
        f.write('\n'.join(body) + '\n')
    f.write('\n\tend\n')

# ---- header: dos.h body (defines + structs) + dos_proto.h prototypes ----
h = dos_h
h = h.replace('#include <sys/cdefs.h>\n', '')
h = h.replace('#include <x68k/dos_inline.h>\n', '')
h = h.replace('#include <x68k/dos_proto.h>\n', '')
h = h.replace(' __attribute__((__packed__,__aligned__(2)))', '')
h = h.replace('__BEGIN_DECLS\n', '').replace('__END_DECLS\n', '')
# vbcc lays out an `unsigned` bitfield container as 4 bytes; the packed
# original packs the FCB blk flag byte into 1 byte.  An `unsigned char`
# container reproduces the packed layout exactly (probe-verified).
h = re.sub(r'(\t\t)unsigned(\s+(?:mode|unknown|physdrv)\s*:)',
           r'\1unsigned char\2', h)
assert '__attribute__' not in h and 'cdefs' not in h
assert 'unsigned char\tmode' in h.replace(' ', '\t') or 'mode' in h
with open('/home/hatch/workspace/tools/vbcc-x68k/doslib/dos.h', 'w') as f:
    f.write('/* Human68k DOS calls for vbcc: defines + structs from elf2x68k\n')
    f.write('   libx68k x68k/dos.h; prototypes from the dos_inline.h\n')
    f.write('   declarations (cross-checked against dos_proto.h).\n')
    f.write('   Generated by gen_dos.py; wrappers in doslib.o. */\n')
    f.write(h.rstrip() + '\n\n')
    f.write('\n'.join(proto_lines) + '\n')

print(f'generated {len(wrappers)} wrappers')
print('\n'.join(r for r in report if 'movem=True' in r or 'SPECIAL' in r))
