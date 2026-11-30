/* _PDCLIB_remove - X68000 / Human68k DOS implementation. */
#ifndef REGTEST
#include "pdclib/_PDCLIB_glue.h"
extern long dos_delete( const char * name );
int _PDCLIB_remove( const char * pathname )
{
    return ( dos_delete( pathname ) < 0 ) ? -1 : 0;
}
#endif
