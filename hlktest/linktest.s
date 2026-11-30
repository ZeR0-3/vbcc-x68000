	idnt	"linktest.c"
	opt o+,ol+,op+,oc+,ot+,oj+,ob+,om+
	section	"CODE",code
	public	_main
	cnop	0,4
_main
	movem.l	l4,-(a7)
	move.l	#_pcm8a_vsyncint_off,d0
	move.l	d0,-(a7)
	move.l	#_pcm8a_vsyncint_on,d0
	move.l	d0,-(a7)
	pea	l3
	jsr	_printf
	moveq	#0,d0
	add.w	#12,a7
l1
l4	reg
l6	equ	0
	rts
	cnop	0,4
l3
	dc.b	112
	dc.b	99
	dc.b	109
	dc.b	56
	dc.b	97
	dc.b	95
	dc.b	111
	dc.b	110
	dc.b	61
	dc.b	37
	dc.b	108
	dc.b	120
	dc.b	32
	dc.b	111
	dc.b	102
	dc.b	102
	dc.b	61
	dc.b	37
	dc.b	108
	dc.b	120
	dc.b	10
	dc.b	0
	public	_printf
	public	_pcm8a_vsyncint_on
	public	_pcm8a_vsyncint_off
