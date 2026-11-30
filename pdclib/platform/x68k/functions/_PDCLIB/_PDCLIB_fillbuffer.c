/* _PDCLIB_fillbuffer - X68000 / Human68k DOS implementation. */
#include <stdio.h>
#ifndef REGTEST
#include "pdclib/_PDCLIB_glue.h"
#include "pdclib/_PDCLIB_platform_errno.h"
extern long dos_read( long fd, void * buf, long len );
int _PDCLIB_fillbuffer( struct _PDCLIB_file_t * stream )
{
    long rc = dos_read( ( long )stream->handle, stream->buffer, ( long )stream->bufsize );
    if ( rc > 0 )
    {
        stream->pos.offset += rc;
        stream->bufend = ( _PDCLIB_size_t )rc;
        stream->bufidx = 0;
        return 0;
    }
    if ( rc < 0 )
    {
        *_PDCLIB_errno_func() = _PDCLIB_EIO;
        stream->status |= _PDCLIB_ERRORFLAG;
        return EOF;
    }
    stream->status |= _PDCLIB_EOFFLAG;
    return EOF;
}
#endif
