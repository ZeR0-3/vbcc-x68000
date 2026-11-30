	idnt	"minilib.c"
	opt o+,ol+,op+,oc+,ot+,oj+,ob+,om+
	section	"CODE",code
	cnop	0,4
l1
	subq.w	#4,a7
	movem.l	l7,-(a7)
	move.l	#0,(0+l9,a7)
	bra	l5
l4
	addq.l	#1,(0+l9,a7)
l5
	move.l	(8+l9,a7),a0
	add.l	(0+l9,a7),a0
	tst.b	(a0)
	bne	l4
l6
	move.l	(0+l9,a7),d0
l2
l7	reg
l9	equ	0
	addq.w	#4,a7
	rts
; stacksize=4
	opt o+,ol+,op+,oc+,ot+,oj+,ob+,om+
	public	_puts
	cnop	0,4
_puts
	movem.l	l17,-(a7)
	move.l	(4+l19,a7),-(a7)
	jsr	l1
	move.l	d0,-(a7)
	move.l	(12+l19,a7),-(a7)
	move.l	#1,-(a7)
	jsr	_dos_write
	add.w	#16,a7
	tst.l	d0
	bge	l13
l12
	moveq	#-1,d0
	bra	l10
l13
	move.l	#2,-(a7)
	pea	l16
	move.l	#1,-(a7)
	jsr	_dos_write
	add.w	#12,a7
	tst.l	d0
	bge	l15
l14
	moveq	#-1,d0
	bra	l10
l15
	moveq	#0,d0
l10
l17	reg
l19	equ	0
	rts
	cnop	0,4
l16
	dc.b	13
	dc.b	10
	dc.b	0
	opt o+,ol+,op+,oc+,ot+,oj+,ob+,om+
	public	_putchar
	cnop	0,4
_putchar
	subq.w	#4,a7
	movem.l	l28,-(a7)
	move.b	(11+l30,a7),(0+l30,a7)
	moveq	#10,d0
	cmp.l	(8+l30,a7),d0
	bne	l23
l22
	move.l	#1,-(a7)
	pea	l24
	move.l	#1,-(a7)
	jsr	_dos_write
	add.w	#12,a7
l23
	move.l	#1,-(a7)
	lea	(4+l30,a7),a0
	move.l	a0,-(a7)
	move.l	#1,-(a7)
	jsr	_dos_write
	add.w	#12,a7
	tst.l	d0
	bge	l26
l25
	moveq	#-1,d0
	bra	l27
l26
	move.l	(8+l30,a7),d0
l27
l20
l28	reg
l30	equ	0
	addq.w	#4,a7
	rts
	cnop	0,4
l24
	dc.b	13
	dc.b	0
	public	_dos_write
