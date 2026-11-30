; Raw Human68k DOS glue for vbcc (stack-based ABI, args are long slots).
; DOS calls are F-line traps: push args, execute the 0xFFxx word, clean stack.
; _WRITE stack layout (from libx68k write.o): len(long), buf(long), fd(word).

	section	"CODE",code
	public	_dos_write

; long dos_write(long fd, const char *buf, long len)
_dos_write
	move.l	4(a7),d0		; fd
	move.l	8(a7),a0		; buf
	move.l	12(a7),d1		; len
	move.l	d1,-(a7)
	move.l	a0,-(a7)
	move.w	d0,-(a7)
	dc.w	$ff40			; DOS _WRITE
	lea	10(a7),a7
	rts				; d0 = bytes written or negative error
