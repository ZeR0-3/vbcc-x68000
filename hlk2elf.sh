#!/bin/sh
# hlk2elf.sh - convert a Human68k HLK-format object (.o from HAS/XC)
# into an ELF object that vlink can link into vbcc programs.
# Uses elf2x68k's x68k2elf.py with -k (keep the leading underscore of
# XC-style symbols, which is what vbcc's ABI expects).
# Usage: hlk2elf.sh input.o output.o
exec python3 "$HOME/workspace/tools/m68k-xelf/bin/x68k2elf.py" -k "$1" "$2"
