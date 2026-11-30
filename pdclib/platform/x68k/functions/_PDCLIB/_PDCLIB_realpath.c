/* _PDCLIB_realpath - X68000: no canonicalization, return a copy. */
#ifndef REGTEST
#include "pdclib/_PDCLIB_glue.h"
#include <stdlib.h>
#include <string.h>
char * _PDCLIB_realpath( const char * path )
{
    char * rc = ( char * )malloc( strlen( path ) + 1 );
    if ( rc != NULL )
        strcpy( rc, path );
    return rc;
}
#endif
