/* remove( const char * ) - X68000 platform version.
   Mirrors the PDClib core logic (refuse to remove an open file),
   but calls _PDCLIB_remove() instead of a POSIX unlink(). */
#include <stdio.h>
#ifndef REGTEST
#include <string.h>
#include "pdclib/_PDCLIB_glue.h"
#include "pdclib/_PDCLIB_platform_errno.h"
extern struct _PDCLIB_file_t * _PDCLIB_filelist;
int remove( const char * pathname )
{
    struct _PDCLIB_file_t * current = _PDCLIB_filelist;
    while ( current != NULL )
    {
        if ( ( current->filename != NULL ) && ( strcmp( current->filename, pathname ) == 0 ) )
        {
            return EOF;
        }
        current = current->next;
    }
    if ( _PDCLIB_remove( pathname ) != 0 )
    {
        *_PDCLIB_errno_func() = _PDCLIB_EIO;
        return EOF;
    }
    return 0;
}
#endif
