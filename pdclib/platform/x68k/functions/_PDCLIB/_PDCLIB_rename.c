/* _PDCLIB_rename - X68000 / Human68k DOS implementation.
   Note: DOS _RENAME fails if the new name already exists. */
#ifndef REGTEST
#include "pdclib/_PDCLIB_glue.h"
extern long dos_rename( const char * oldname, const char * newname );
int _PDCLIB_rename( const char * oldpath, const char * newpath )
{
    return ( dos_rename( oldpath, newpath ) < 0 ) ? -1 : 0;
}
#endif
