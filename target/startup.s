; vbcc X68000 (Human68k) startup - AURA68 PoC
; Entry state (set by Human68k loader): a7 = top of program memory block,
; a0 = base page (PSP). We clear BSS, call main, exit via DOS _EXIT2.
; DOS calls are F-line traps: the function code word itself is executed.

	section	"CODE",code
	public	_start
	xref	_main
	xref	__edata
	xref	__end

_start
	lea	__edata,a0		; BSS begins right after data
	move.l	a0,d0
	addq.l	#1,d0			; round up to even
	and.l	#-2,d0
	move.l	d0,a0
	lea	__end,a1
	bra.s	bss_test
bss_loop
	clr.b	(a0)+
bss_test
	cmp.l	a1,a0
	blo.s	bss_loop

	jsr	_main			; int main(void), result in d0

	move.w	d0,-(a7)		; exit code (word)
	dc.w	$ff4c			; DOS _EXIT2
hang	bra.s	hang			; never reached
