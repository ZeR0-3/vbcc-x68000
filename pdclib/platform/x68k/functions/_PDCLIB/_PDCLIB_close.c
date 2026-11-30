/* _PDCLIB_close - X68000 / Human68k DOS implementation. */
#include <stdio.h>
#ifndef REGTEST
#include "pdclib/_PDCLIB_glue.h"
extern long dos_close( long fd );
int _PDCLIB_close( _PDCLIB_fd_t fd )
{
    return ( dos_close( ( long )fd ) < 0 ) ? EOF : 0;
}
#endif
