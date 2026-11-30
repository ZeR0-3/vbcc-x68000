	xdef	_probe
	xref	extsym
	section	CODE,code
A7ID	set	4
_probe:
	move.w	A7ID+2(sp),d0	* mid-line star comment
	bne.b	__loc1
	moveq	#-1,d0
__loc1:
	move.l	#extsym,a0
	cmp.w	#(512<<1),d0
	rts
A7ID	set	8
	offset	0
arg1_l	ds.b	2
arg1_w	ds.b	1
	section	CODE,code
MYMAC	macro	REG
	move.w	\REG,d1
	endm
	MYMAC	d2
	rept	2
	nop
	endr
	even
