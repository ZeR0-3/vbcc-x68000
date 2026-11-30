; startup_pdclib.s - startup for PDClib programs.
; Clears BSS, calls main, then routes the return value through
; PDClib's exit() so atexit handlers run and streams are flushed.
;
; Memory: Human68k hands a freshly loaded program the largest free
; memory block; for vlink xfile output that is everything up to the
; top of RAM (measured: block_end == $C00000 on a 12 MB machine,
; while an elf2x68k program's block ends just past its image).
; Unless the program shrinks its own block, DOS _MALLOC finds no
; free pool and _EXEC cannot load a child.  So at entry we fetch
; our PSP via _GETPDB (note: a0 at .X entry is 0 -- measured, it
; is NOT the base page), SETBLOCK the block down to
; (_end - PSP + $18000 margin -- the margin matches what elf2x68k
; programs get, measured) and move SP to the new block top.
	section	"CODE",code
	public	_start
	xref	_main
	xref	_exit
	xref	__edata
	xref	__end
_start
	dc.w	$ff81		; _GETPDB: d0 = PSP
	move.l	d0,d2		; d2 = PSP
	lea	_psp_save,a0
	move.l	d0,(a0)		; save PSP across the DOS call
	lea	__end,a1
	move.l	a1,d0
	sub.l	d2,d0		; image+BSS size from PSP
	add.l	#$18000,d0	; + stack/heap margin
	move.l	d0,-(a7)	; SETBLOCK stack: [memptr.l][len.l]
	move.l	d2,-(a7)
	dc.w	$ff4a		; _SETBLOCK
	addq.l	#8,a7
	lea	_psp_save,a0
	move.l	(a0),d2		; PSP
	lea	__end,a1
	move.l	a1,d0
	sub.l	d2,d0
	add.l	#$18000,d0
	add.l	d2,d0		; new block top
	movea.l	d0,a7		; SP = block top
	lea	__edata,a0
	lea	__end,a1
	bra.s	.test
.loop
	clr.b	(a0)+
.test
	cmpa.l	a1,a0
	bcs.s	.loop
	jsr	_main
	move.l	d0,-(a7)
	jsr	_exit
	bra.s	*
	section	"DATA",data
_psp_save
	dc.l	0
