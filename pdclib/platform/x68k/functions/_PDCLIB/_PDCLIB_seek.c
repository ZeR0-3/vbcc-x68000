/* _PDCLIB_seek - X68000 / Human68k DOS implementation.
   DOS seek modes match SEEK_SET/SEEK_CUR/SEEK_END (0/1/2). */
#include <stdio.h>
#include <stdint.h>
#ifndef REGTEST
#include "pdclib/_PDCLIB_glue.h"
#include "pdclib/_PDCLIB_platform_errno.h"
extern long dos_seek( long fd, long off, long whence );
_PDCLIB_int_least64_t _PDCLIB_seek( struct _PDCLIB_file_t * stream, _PDCLIB_int_least64_t offset, int whence )
{
    long rc;
    switch ( whence )
    {
        case SEEK_SET:
        case SEEK_CUR:
        case SEEK_END:
            break;
        default:
            *_PDCLIB_errno_func() = _PDCLIB_EINVAL;
            return EOF;
    }
    if ( offset > 0x7fffffffLL || offset < -0x7fffffffLL - 1 )
    {
        *_PDCLIB_errno_func() = _PDCLIB_EINVAL;
        return EOF;
    }
    rc = dos_seek( ( long )stream->handle, ( long )offset, ( long )whence );
    if ( rc < 0 )
    {
        *_PDCLIB_errno_func() = _PDCLIB_EIO;
        return EOF;
    }
    stream->ungetidx = 0;
    stream->bufidx = 0;
    stream->bufend = 0;
    stream->pos.offset = rc;
    return rc;
}
#endif
