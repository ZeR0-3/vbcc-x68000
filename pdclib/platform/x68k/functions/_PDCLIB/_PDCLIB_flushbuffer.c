/* _PDCLIB_flushbuffer - X68000 / Human68k DOS implementation. */
#include <stdio.h>
#include <string.h>
#ifndef REGTEST
#include "pdclib/_PDCLIB_glue.h"
#include "pdclib/_PDCLIB_platform_errno.h"
extern long dos_write( long fd, const void * buf, long len );
int _PDCLIB_flushbuffer( struct _PDCLIB_file_t * stream )
{
    _PDCLIB_size_t written = 0;
    long rc;
    if ( !( stream->status & _PDCLIB_FBIN ) )
    {
        /* Text stream conversion not done (DOS text mode == binary here). */
    }
    rc = dos_write( ( long )stream->handle, stream->buffer, ( long )( stream->bufidx ) );
    if ( rc < 0 )
    {
        *_PDCLIB_errno_func() = _PDCLIB_EIO;
        stream->status |= _PDCLIB_ERRORFLAG;
        return EOF;
    }
    written = ( _PDCLIB_size_t )rc;
    stream->pos.offset += rc;
    if ( written == stream->bufidx )
    {
        stream->bufidx = 0;
        return 0;
    }
    stream->bufidx -= written;
    memmove( stream->buffer, stream->buffer + written, stream->bufidx );
    return EOF;
}
#endif
