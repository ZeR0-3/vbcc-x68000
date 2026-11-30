	idnt	"abitest.c"
	opt o+,ol+,op+,oc+,ot+,oj+,ob+,om+
	section	"CODE",code
	public	_callit
	cnop	0,4
_callit
	movem.l	l3,-(a7)
	move.l	#42,-(a7)
	move.l	(8+l5,a7),-(a7)
	move.l	#1,-(a7)
	jsr	_extfn
	add.w	#12,a7
l1
l3	reg
l5	equ	0
	rts
	opt o+,ol+,op+,oc+,ot+,oj+,ob+,om+
	public	_getval
	cnop	0,4
_getval
	movem.l	l8,-(a7)
	moveq	#7,d0
l6
l8	reg
l10	equ	0
	rts
; stacksize=0
	public	_extfn
