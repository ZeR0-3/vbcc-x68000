#!/bin/sh
# Build PDClib (x68k platform) with the cross vbcc into vobj objects.
set -e
export VBCC=$HOME/workspace/tools/vbcc-x68k
export PATH=$VBCC/bin:$PATH
PD=$HOME/workspace/tools/pdclib
OUT=$HOME/workspace/tools/vbcc-x68k/pdclib-build/obj
rm -rf $OUT
mkdir -p $OUT
INC="-I$HOME/workspace/tools/vbcc-x68k/pdclib-build/override -I$PD/include -I$PD/platform/x68k/include"
FAIL=0
compile() {
    src="$1"
    obj="$OUT/$(echo "$src" | sed 's|.*/||; s|\.c$|.o|')"
    if [ ! -f "$obj" ]; then
        if ! vbccm68k -quiet -DHAVE_MMAP=0 $INC -o=/tmp/pdclib_tmp.s "$src" 2>/tmp/pdclib_err.txt; then
            echo "FAIL: $src"; cat /tmp/pdclib_err.txt; FAIL=1; return
        fi
        vasmm68k_mot -quiet -Fvobj -o "$obj" /tmp/pdclib_tmp.s || { echo "ASM FAIL: $src"; FAIL=1; }
    fi
}
for f in $(find $PD/functions -name '*.c' | grep -v /threads/ | grep -v /_tzcode/ | grep -v "functions/time/"| grep -v "_PDCLIB_fp_from_dbl.c" | grep -v "_PDCLIB_fp_from_ldbl.c" | grep -v "functions/stdio/remove.c" | sort); do compile "$f"; done
for f in $(find $PD/platform/x68k/functions -name '*.c' | sort); do compile "$f"; done
echo "build done, FAIL=$FAIL"
ls $OUT | wc -l
