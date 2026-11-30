	idnt	"xsptest.c"
	opt o+,ol+,op+,oc+,ot+,oj+,ob+,om+
	section	"CODE",code
	public	_main
	cnop	0,4
_main
	sub.w	#24,a7
	movem.l	l40,-(a7)
	move.l	#0,(4+l42,a7)
	move.l	#6,-(a7)
	jsr	__iocs_crtmod
	jsr	__iocs_sp_on
	move.l	#0,-(a7)
	move.l	#0,-(a7)
	move.l	#0,-(a7)
	jsr	__iocs_bgctrlst
	move.l	#0,-(a7)
	move.l	#1,-(a7)
	move.l	#1,-(a7)
	jsr	__iocs_bgctrlst
	pea	l6
	jsr	_printf
	jsr	__iocs_b_curoff
	pea	l7
	pea	l8
	jsr	_fopen
	move.l	d0,(48+l42,a7)
	add.w	#40,a7
	bne	l10
l9
	move.l	#16,-(a7)
	jsr	__iocs_crtmod
	pea	l11
	jsr	_printf
	moveq	#1,d0
	addq.w	#8,a7
	bra	l4
l10
	move.l	(8+l42,a7),-(a7)
	move.l	#256,-(a7)
	move.l	#128,-(a7)
	pea	l2
	jsr	_fread
	move.l	(24+l42,a7),-(a7)
	jsr	_fclose
	pea	l12
	pea	l13
	jsr	_fopen
	move.l	d0,(36+l42,a7)
	add.w	#28,a7
	bne	l15
l14
	move.l	#16,-(a7)
	jsr	__iocs_crtmod
	pea	l16
	jsr	_printf
	moveq	#1,d0
	addq.w	#8,a7
	bra	l4
l15
	move.l	(8+l42,a7),-(a7)
	move.l	#256,-(a7)
	move.l	#2,-(a7)
	pea	l3
	jsr	_fread
	move.l	(24+l42,a7),-(a7)
	jsr	_fclose
	move.l	#0,(20+l42,a7)
	add.w	#20,a7
	bra	l18
l17
	move.w	(2+l42,a7),d0
	lsl.w	#1,d0
	lea	l3,a0
	add.w	d0,a0
	moveq	#0,d0
	move.w	(a0),d0
	move.l	d0,-(a7)
	moveq	#16,d1
	move.l	(4+l42,a7),d0
	jsr	__divs
	move.l	d0,d2
	move.l	d2,-(a7)
	moveq	#15,d0
	and.l	(8+l42,a7),d0
	or.l	#-2147483648,d0
	move.l	d0,-(a7)
	jsr	__iocs_spalet
	add.w	#12,a7
l20
	addq.l	#1,(0+l42,a7)
l18
	cmp.l	#256,(0+l42,a7)
	blt	l17
l19
	jsr	_xsp_on
	move.l	#257,-(a7)
	pea	l1
	pea	l2
	jsr	_xsp_pcgdat_set
	pea	l21
	jsr	_printf
	move.w	#136,(28+l42,a7)
	move.w	#136,(30+l42,a7)
	move.w	#0,(32+l42,a7)
	move.w	#319,(34+l42,a7)
	add.w	#16,a7
	bra	l23
l22
	move.l	#1,-(a7)
	jsr	_xsp_vsync2
	move.l	#0,-(a7)
	jsr	__iocs_joyget
	move.l	d0,(28+l42,a7)
	move.b	(31+l42,a7),d0
	and.b	#1,d0
	addq.w	#8,a7
	bne	l26
l27
	cmp.w	#16,(14+l42,a7)
	ble	l26
l25
	subq.w	#1,(14+l42,a7)
l26
	move.b	(23+l42,a7),d0
	and.b	#2,d0
	bne	l29
l30
	cmp.w	#256,(14+l42,a7)
	bge	l29
l28
	addq.w	#1,(14+l42,a7)
l29
	move.b	(23+l42,a7),d0
	and.b	#4,d0
	bne	l32
l33
	cmp.w	#16,(12+l42,a7)
	ble	l32
l31
	subq.w	#1,(12+l42,a7)
l32
	move.b	(23+l42,a7),d0
	and.b	#8,d0
	bne	l35
l36
	cmp.w	#256,(12+l42,a7)
	bge	l35
l34
	addq.w	#1,(12+l42,a7)
l35
	move.w	(18+l42,a7),d0
	ext.l	d0
	move.l	d0,-(a7)
	move.w	(20+l42,a7),d0
	ext.l	d0
	move.l	d0,-(a7)
	move.w	(22+l42,a7),d0
	ext.l	d0
	move.l	d0,-(a7)
	move.w	(24+l42,a7),d0
	ext.l	d0
	move.l	d0,-(a7)
	jsr	_xsp_set
	jsr	_xsp_out
	addq.l	#1,(20+l42,a7)
	add.w	#16,a7
l23
	move.l	#255,-(a7)
	jsr	__dos_inpout
	addq.w	#4,a7
	tst.l	d0
	bne	l24
l37
	cmp.l	#3600,(4+l42,a7)
	blt	l22
l24
	move.w	(14+l42,a7),d0
	ext.l	d0
	move.l	d0,-(a7)
	move.w	(16+l42,a7),d0
	ext.l	d0
	move.l	d0,-(a7)
	move.l	(12+l42,a7),-(a7)
	pea	l38
	jsr	_printf
	jsr	_xsp_off
	move.l	#16,-(a7)
	jsr	__iocs_crtmod
	pea	l39
	jsr	_printf
	moveq	#0,d0
	add.w	#24,a7
l4
l40	reg	d2
	movem.l	(a7)+,d2
l42	equ	4
	add.w	#24,a7
	rts
	cnop	0,4
l11
	dc.b	80
	dc.b	65
	dc.b	78
	dc.b	69
	dc.b	76
	dc.b	46
	dc.b	83
	dc.b	80
	dc.b	32
	dc.b	111
	dc.b	112
	dc.b	101
	dc.b	110
	dc.b	32
	dc.b	102
	dc.b	97
	dc.b	105
	dc.b	108
	dc.b	101
	dc.b	100
	dc.b	10
	dc.b	0
	cnop	0,4
l16
	dc.b	80
	dc.b	65
	dc.b	78
	dc.b	69
	dc.b	76
	dc.b	46
	dc.b	80
	dc.b	65
	dc.b	76
	dc.b	32
	dc.b	111
	dc.b	112
	dc.b	101
	dc.b	110
	dc.b	32
	dc.b	102
	dc.b	97
	dc.b	105
	dc.b	108
	dc.b	101
	dc.b	100
	dc.b	10
	dc.b	0
	cnop	0,4
l6
	dc.b	88
	dc.b	83
	dc.b	80
	dc.b	32
	dc.b	84
	dc.b	69
	dc.b	83
	dc.b	84
	dc.b	58
	dc.b	32
	dc.b	109
	dc.b	111
	dc.b	118
	dc.b	101
	dc.b	32
	dc.b	119
	dc.b	105
	dc.b	116
	dc.b	104
	dc.b	32
	dc.b	106
	dc.b	111
	dc.b	121
	dc.b	115
	dc.b	116
	dc.b	105
	dc.b	99
	dc.b	107
	dc.b	44
	dc.b	32
	dc.b	107
	dc.b	101
	dc.b	121
	dc.b	32
	dc.b	116
	dc.b	111
	dc.b	32
	dc.b	101
	dc.b	120
	dc.b	105
	dc.b	116
	dc.b	10
	dc.b	0
	cnop	0,4
l7
	dc.b	114
	dc.b	98
	dc.b	0
	cnop	0,4
l8
	dc.b	80
	dc.b	65
	dc.b	78
	dc.b	69
	dc.b	76
	dc.b	46
	dc.b	83
	dc.b	80
	dc.b	0
	cnop	0,4
l12
	dc.b	114
	dc.b	98
	dc.b	0
	cnop	0,4
l13
	dc.b	80
	dc.b	65
	dc.b	78
	dc.b	69
	dc.b	76
	dc.b	46
	dc.b	80
	dc.b	65
	dc.b	76
	dc.b	0
	cnop	0,4
l21
	dc.b	88
	dc.b	83
	dc.b	80
	dc.b	32
	dc.b	79
	dc.b	78
	dc.b	32
	dc.b	79
	dc.b	75
	dc.b	10
	dc.b	0
	cnop	0,4
l38
	dc.b	70
	dc.b	82
	dc.b	65
	dc.b	77
	dc.b	69
	dc.b	83
	dc.b	61
	dc.b	37
	dc.b	100
	dc.b	32
	dc.b	80
	dc.b	79
	dc.b	83
	dc.b	61
	dc.b	37
	dc.b	100
	dc.b	44
	dc.b	37
	dc.b	100
	dc.b	10
	dc.b	0
	cnop	0,4
l39
	dc.b	88
	dc.b	83
	dc.b	80
	dc.b	32
	dc.b	84
	dc.b	69
	dc.b	83
	dc.b	84
	dc.b	32
	dc.b	68
	dc.b	79
	dc.b	78
	dc.b	69
	dc.b	10
	dc.b	0
	public	__divs
	public	_fclose
	public	_fopen
	public	_printf
	public	_fread
	public	__iocs_crtmod
	public	__iocs_b_curoff
	public	__iocs_joyget
	public	__iocs_sp_on
	public	__iocs_bgctrlst
	public	__iocs_spalet
	public	__dos_inpout
	public	_xsp_on
	public	_xsp_off
	public	_xsp_pcgdat_set
	public	_xsp_vsync2
	public	_xsp_set
	public	_xsp_out
	section	"BSS",bss
	cnop	0,4
l1
	ds.b	257
	cnop	0,4
l2
	ds.b	32768
	cnop	0,4
l3
	ds.b	512
