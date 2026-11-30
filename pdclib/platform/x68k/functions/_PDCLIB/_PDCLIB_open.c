/* _PDCLIB_open - X68000 / Human68k DOS implementation.
   Part of the x68k platform overlay for PDCLib. */
#include <stdio.h>
#ifndef REGTEST
#include "pdclib/_PDCLIB_glue.h"
#include "pdclib/_PDCLIB_platform_errno.h"

extern long dos_open( const char * name, long mode );
extern long dos_create( const char * name, long attr );
extern long dos_seek( long fd, long off, long whence );

_PDCLIB_fd_t _PDCLIB_open( const char * const filename, unsigned int mode )
{
    long fd;
    switch ( mode & ( _PDCLIB_FREAD | _PDCLIB_FWRITE | _PDCLIB_FAPPEND | _PDCLIB_FRW ) )
    {
        case _PDCLIB_FREAD:                        /* "r"  */
            fd = dos_open( filename, 0 );
            break;
        case _PDCLIB_FWRITE:                       /* "w"  */
            fd = dos_create( filename, 0x20 );
            break;
        case _PDCLIB_FAPPEND:                      /* "a"  */
            fd = dos_open( filename, 1 );
            if ( fd < 0 )
                fd = dos_create( filename, 0x20 );
            if ( fd >= 0 )
                dos_seek( fd, 0, 2 );
            break;
        case _PDCLIB_FREAD | _PDCLIB_FRW:          /* "r+" */
            fd = dos_open( filename, 2 );
            break;
        case _PDCLIB_FWRITE | _PDCLIB_FRW:         /* "w+" */
            fd = dos_create( filename, 0x20 );
            break;
        case _PDCLIB_FAPPEND | _PDCLIB_FRW:        /* "a+" */
            fd = dos_open( filename, 2 );
            if ( fd < 0 )
                fd = dos_create( filename, 0x20 );
            if ( fd >= 0 )
                dos_seek( fd, 0, 2 );
            break;
        default:
            return _PDCLIB_NOHANDLE;
    }
    if ( fd < 0 )
    {
        *_PDCLIB_errno_func() = _PDCLIB_ENOENT;
        return _PDCLIB_NOHANDLE;
    }
    return ( _PDCLIB_fd_t )fd;
}
#endif
