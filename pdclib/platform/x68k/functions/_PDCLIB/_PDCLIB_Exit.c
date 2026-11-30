/* _PDCLIB_Exit - X68000 / Human68k DOS implementation. */
#ifndef REGTEST
#include "pdclib/_PDCLIB_glue.h"
extern void dos_exit2( long code );
_PDCLIB_Noreturn void _PDCLIB_Exit( int status )
{
    dos_exit2( ( long )status );
    for ( ;; );
}
#endif
