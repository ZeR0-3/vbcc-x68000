; doswrap.s - C-callable Human68k DOS wrappers for the PDClib glue.
; vbcc ABI: stack args (long slots), return in d0.
; DOS argument layouts measured from libx68k disassembly (elf2x68k):
;   _OPEN   $FF3D [name.l][mode.w]        clean 6
;   _CREATE $FF3C [name.l][attr.w]        clean 6
;   _CLOSE  $FF3E [fd.w]                  clean 2
;   _READ   $FF3F [fd.w][buf.l][len.l]    clean 10
;   _WRITE  $FF40 [fd.w][buf.l][len.l]    clean 10
;   _DELETE $FF41 [name.l]                clean 4
;   _SEEK   $FF42 [fd.w][off.l][whence.w] clean 8
;   _RENAME $FF86 [old.l][new.l]          clean 8
;   _MALLOC $FF48 [size.l] / _MFREE $FF49 [ptr.l]  clean 4 (documented layout)
;   _EXIT2  $FF4C [code.w]                clean 2
; All wrappers load args into registers first, then build the DOS stack.

	section	"CODE",code

	public	_dos_open
; long dos_open(const char *name, long mode)
_dos_open
	move.l	4(a7),a0	; name
	move.l	8(a7),d0	; mode
	move.w	d0,-(a7)
	move.l	a0,-(a7)
	dc.w	$FF3D
	addq.l	#6,a7
	rts

	public	_dos_create
; long dos_create(const char *name, long attr)
_dos_create
	move.l	4(a7),a0
	move.l	8(a7),d0
	move.w	d0,-(a7)
	move.l	a0,-(a7)
	dc.w	$FF3C
	addq.l	#6,a7
	rts

	public	_dos_close
; long dos_close(long fd)
_dos_close
	move.l	4(a7),d0
	move.w	d0,-(a7)
	dc.w	$FF3E
	addq.l	#2,a7
	rts

	public	_dos_read
; long dos_read(long fd, void *buf, long len)
_dos_read
	move.l	12(a7),d1	; len
	move.l	8(a7),a0	; buf
	move.l	4(a7),d0	; fd
	move.l	d1,-(a7)
	move.l	a0,-(a7)
	move.w	d0,-(a7)
	dc.w	$FF3F
	lea	10(a7),a7
	rts

	public	_dos_write
; long dos_write(long fd, const void *buf, long len)
_dos_write
	move.l	12(a7),d1
	move.l	8(a7),a0
	move.l	4(a7),d0
	move.l	d1,-(a7)
	move.l	a0,-(a7)
	move.w	d0,-(a7)
	dc.w	$FF40
	lea	10(a7),a7
	rts

	public	_dos_delete
; long dos_delete(const char *name)
_dos_delete
	move.l	4(a7),-(a7)
	dc.w	$FF41
	addq.l	#4,a7
	rts

	public	_dos_seek
; long dos_seek(long fd, long off, long whence)
_dos_seek
	move.l	12(a7),d1	; whence
	move.l	8(a7),d0	; off
	move.w	d1,-(a7)
	move.l	d0,-(a7)
	move.l	10(a7),d0	; fd (4 + 6 bytes pushed)
	move.w	d0,-(a7)
	dc.w	$FF42
	addq.l	#8,a7
	rts

	public	_dos_rename
; long dos_rename(const char *oldname, const char *newname)
_dos_rename
	move.l	8(a7),a0	; new
	move.l	4(a7),a1	; old
	move.l	a0,-(a7)
	move.l	a1,-(a7)
	dc.w	$FF86
	addq.l	#8,a7
	rts

	public	_dos_malloc
; void *dos_malloc(long size)
_dos_malloc
	move.l	4(a7),-(a7)
	dc.w	$FF48
	addq.l	#4,a7
	rts

	public	_dos_mfree
; long dos_mfree(void *ptr)
_dos_mfree
	move.l	4(a7),-(a7)
	dc.w	$FF49
	addq.l	#4,a7
	rts

	public	_dos_exit2
; void dos_exit2(long code) - never returns
_dos_exit2
	move.l	4(a7),d0
	move.w	d0,-(a7)
	dc.w	$FF4C

	public	_dos_gettime
; long dos_gettime(void) - DOS _GETTIME $FF2C, packed time in d0
_dos_gettime
	dc.w	$FF2C
	rts

	public	_dos_getdate
; long dos_getdate(void) - DOS _GETDATE $FF2A, packed date in d0
_dos_getdate
	dc.w	$FF2A
	rts
