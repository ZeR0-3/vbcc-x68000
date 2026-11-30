	idnt	"hello.c"
	opt o+,ol+,op+,oc+,ot+,oj+,ob+,om+
	section	"CODE",code
	public	_main
	cnop	0,4
_main
	movem.l	l4,-(a7)
	pea	l3
	jsr	_puts
	moveq	#0,d0
	addq.w	#4,a7
l1
l4	reg
l6	equ	0
	rts
	cnop	0,4
l3
	dc.b	72
	dc.b	101
	dc.b	108
	dc.b	108
	dc.b	111
	dc.b	44
	dc.b	32
	dc.b	118
	dc.b	98
	dc.b	99
	dc.b	99
	dc.b	32
	dc.b	111
	dc.b	110
	dc.b	32
	dc.b	88
	dc.b	54
	dc.b	56
	dc.b	48
	dc.b	48
	dc.b	48
	dc.b	33
	dc.b	0
	public	_puts
