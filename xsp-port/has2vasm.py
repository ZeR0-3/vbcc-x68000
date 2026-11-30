#!/usr/bin/env python3
"""Convert HAS060 assembly sources (XSP) to vasm motorola syntax.

Handles the HAS-isms used by the XSP sources:
  .globl -> xdef/xref (decided by whether the symbol is defined in the set)
  .local -> dropped (file scope) / name\\@ renaming (macro scope)
  @@: / @F / @B local labels -> unique __LC labels (\\@ suffix inside macros)
  NAME .macro p1,p2 -> NAME macro p1,p2 ; body param refs -> \\param
  NAME = expr -> NAME set expr
  .include/.text/.data/.bss/.even/.if/.else/.endif/.rept/.endr/.endm/.offset
      -> undotted vasm forms (sections renamed to vbcc's CODE/DATA/BSS)
  '*' comments (after whitespace) -> ';' comments
Include order for local-label resolution follows XSPsys.s's include tree.
"""
import os, re, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "/home/hatch/workspace/tools/x68k_xsp/XSP"
DST = sys.argv[2] if len(sys.argv) > 2 else "/home/hatch/workspace/tools/vbcc-x68k/xsp-port/src"
if len(sys.argv) > 3:
    FILES = sys.argv[3].split(",")
    ROOT = FILES[0]
else:
    FILES = ["XSPsys.s", "XSPset.s", "XSPsetas.s", "XSPfnc.s", "XSPout.s",
             "XSP128.s", "XSP512.s", "XSP512b.s", "XSPmem.s"]
    ROOT = "XSPsys.s"
INCLUDE_ORDER = {  # for flattening: parent -> [children in order]
    "XSPsys.s": ["XSPset.s", "XSPsetas.s", "XSPfnc.s", "XSPout.s", "XSPmem.s"],
    "XSPout.s": ["XSP128.s", "XSP512.s", "XSP512b.s"],
}

def read(fn):
    with open(os.path.join(SRC, fn), "rb") as f:
        return f.read().decode("cp932", errors="replace").splitlines()

raw = {fn: read(fn) for fn in FILES}

# ---------- pass 0: defined labels across the whole set ----------
defined = set()
for fn, lines in raw.items():
    for ln in lines:
        m = re.match(r"^([A-Za-z_][\w.$]*):", ln)
        if m:
            defined.add(m.group(1))

# ---------- flatten in include order for LC numbering ----------
def flatten(fn, out):
    for i, ln in enumerate(raw[fn]):
        out.append((fn, i, ln))
        m = re.search(r"\.include\s+(\S+)", ln)
        if m and m.group(1) in INCLUDE_ORDER.get(fn, []):
            flatten(m.group(1), out)
flat = []
flatten(ROOT, flat)

# LC definitions in flattened order: (flat_index, name, in_macro_flag)
lc_defs = []          # list of dicts
lc_counter = 0
in_macro = False
for idx, (fn, i, ln) in enumerate(flat):
    code = ln.split("*")[0] if not ln.lstrip().startswith("*") else ""
    if re.search(r"\.macro\b", ln):
        in_macro = True
    if re.search(r"\.endm\b", ln):
        in_macro = False
    if re.match(r"^\s*@@:", ln):
        lc_counter += 1
        name = f"__LC{lc_counter}" + ("\\@" if in_macro else "")
        lc_defs.append({"flat": idx, "name": name, "in_macro": in_macro,
                        "fn": fn, "line": i})
lc_by_pos = {(d["fn"], d["line"]): d["name"] for d in lc_defs}

def resolve_lc(flat_idx, direction, in_macro_ctx):
    """Find the LC def for an @F/@B reference at flat position flat_idx."""
    cands = lc_defs
    if direction == "F":
        after = [d for d in cands if d["flat"] > flat_idx]
        # prefer a def inside a macro when the ref is inside a macro body
        if in_macro_ctx:
            inm = [d for d in after if d["in_macro"]]
            if inm:
                return inm[0]["name"]
        return after[0]["name"] if after else None
    else:
        before = [d for d in cands if d["flat"] < flat_idx]
        if in_macro_ctx:
            inm = [d for d in before if d["in_macro"]]
            if inm:
                return inm[-1]["name"]
        return before[-1]["name"] if before else None

flat_index_of = {}
for idx, (fn, i, ln) in enumerate(flat):
    flat_index_of.setdefault((fn, i), idx)

# ---------- per-file conversion ----------
def strip_comment(line):
    """Replace a '*' comment (star preceded by whitespace, outside quotes)
    with a ';' comment. Returns the line unchanged if no comment star."""
    in_s = in_d = False
    for i, ch in enumerate(line):
        if ch == "'" and not in_d:
            in_s = not in_s
        elif ch == '"' and not in_s:
            in_d = not in_d
        elif ch == "*" and not in_s and not in_d:
            if i == 0 or line[i - 1] in " \t":
                return line[:i] + ";" + line[i + 1:]
    return line

def fix_numlit(line):
    """HAS numeric literals may contain '_' separators (%1010_1111).
    vasm silently parses only the part before the '_'. Merge them."""
    prev = None
    while prev != line:
        prev = line
        line = re.sub(r"([%$][0-9a-fA-F]+)_([0-9a-fA-F]+)", r"\1\2", line)
        line = re.sub(r"(#\d+)_(\d+)", r"\1\2", line)
    return line

def fix_commas(line):
    """vasm rejects 'op a, b' (space after comma); HAS allows it.
    Collapse ', ' to ',' outside quotes and before any ';' comment."""
    out = []
    in_s = in_d = False
    i = 0
    while i < len(line):
        ch = line[i]
        if ch == "'" and not in_d:
            in_s = not in_s
        elif ch == '"' and not in_s:
            in_d = not in_d
        elif ch == ";" and not in_s and not in_d:
            out.append(line[i:])
            break
        if ch == "," and not in_s and not in_d:
            out.append(",")
            i += 1
            while i < len(line) and line[i] == " ":
                i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)

os.makedirs(DST, exist_ok=True)
report = []
for fn in FILES:
    out = []
    in_macro = False
    macro_params = []
    macro_locals = set()
    block_stack = []  # 'macro' / 'rept' nesting for .endm disambiguation
    for i, orig in enumerate(raw[fn]):
        line = fix_numlit(fix_commas(strip_comment(orig)))
        stripped = line.strip()
        # --- macro definition start
        m = re.match(r"^([A-Za-z_][\w.$]*):?\s*\.macro\s*(.*)$", line)
        if m:
            in_macro = True
            block_stack.append("macro")
            macro_locals = set()
            params = m.group(2).split(";")[0]
            macro_params = [p.strip() for p in params.split(",") if p.strip()]
            out.append(f"{m.group(1)}\tmacro\t{params.strip()}")
            continue
        if re.match(r"^\s*\.rept\b", line):
            block_stack.append("rept")
        if re.match(r"^\s*\.endr\b", line) and block_stack and block_stack[-1] == "rept":
            block_stack.pop()
        if re.match(r"^\s*\.endm\b", line):
            if block_stack and block_stack[-1] == "rept":
                block_stack.pop()
                out.append("\tendr")
                continue
            if block_stack and block_stack[-1] == "macro":
                block_stack.pop()
            in_macro = False
            macro_params = []
            out.append("\tendm")
            continue
        # --- .local
        m = re.match(r"^\s*\.local\s+(.+)$", line)
        if m:
            if in_macro:
                for s in re.split(r"[,\s]+", m.group(1).split(";")[0].strip()):
                    if s:
                        macro_locals.add(s)
            continue  # dropped either way
        # --- .globl
        m = re.match(r"^\s*\.globl\s+(.+)$", line)
        if m:
            syms = [s.strip() for s in m.group(1).split(";")[0].split(",") if s.strip()]
            for s in syms:
                out.append(f"\t{'xdef' if s in defined else 'xref'}\t{s}")
            continue
        # --- LC definition
        if re.match(r"^\s*@@:", line):
            name = lc_by_pos[(fn, i)]
            line = re.sub(r"^(\s*)@@:", r"\1" + name + ":", line, count=1)
        # --- @F/@B references
        if "@F" in line or "@B" in line or "@f" in line or "@b" in line:
            fidx = flat_index_of.get((fn, i), 0)
            def repl(mo):
                nm = resolve_lc(fidx, mo.group(1).upper(), in_macro)
                return nm if nm else mo.group(0)
            line = re.sub(r"@([FBfb])\b", repl, line)
        # --- includes
        m = re.match(r"^(\s*)\.include\s+(\S+)(.*)$", line)
        if m:
            line = f"{m.group(1)}include\t\"{m.group(2)}\""
            out.append(line)
            continue
        # --- section directives
        if re.match(r"^\s*\.text\b", line):
            out.append("\tsection\tCODE,code")
            continue
        if re.match(r"^\s*\.data\b", line):
            out.append("\tsection\tDATA,data")
            continue
        if re.match(r"^\s*\.bss\b", line):
            out.append("\tsection\tBSS,bss")
            continue
        # --- equates: NAME = expr
        m = re.match(r"^([A-Za-z_][\w.$]*)\s*=\s*(.+)$", line)
        if m and not stripped.startswith("="):
            line = f"{m.group(1)}\tset\t{m.group(2)}"
            out.append(line)
            continue
        # --- other dotted directives
        line = re.sub(r"^(\s*)\.(even|if|else|endif|rept|endr|offset)\b", r"\1\2", line)
        line = re.sub(r"^(\s*)\.end\s*$", r"\1", line)
        # --- HAS conditional operator <> is != in vasm
        if re.match(r"^\s*\.?if\b", line):
            line = line.replace("<>", "!=")
        # --- vasm parses a column-0 word as a label: indent directives
        if re.match(r"^(if|else|endif|rept|endr|even|offset|section|include|endm)\b", line):
            line = "\t" + line
        # --- macro body processing
        if in_macro:
            for s in macro_locals:
                line = re.sub(rf"\b{re.escape(s)}\b", s + "\\@", line)
            for pi, p in enumerate(macro_params):
                # vasm macro params are positional: \1 .. \9
                line = re.sub(rf"\b{re.escape(p)}\b", "\\\\" + str(pi + 1), line)
            # vasm cannot evaluate \param in `if`; use string compare
            # (after param substitution, so the backslash is present)
            line = re.sub(r"if\s+\\(\w+)=0\b", r"ifc\t\\\1,0", line)
        out.append(line)
    with open(os.path.join(DST, fn), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    report.append(f"{fn}: {len(raw[fn])} -> {len(out)} lines")
print("\n".join(report))
print(f"LC labels: {lc_counter}, defined labels: {len(defined)}")
