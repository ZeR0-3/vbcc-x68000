/* tmpfile - X68000 simple version: a uniquely-named file in the current
   directory. Unlike the standard, the file is NOT removed automatically
   on close (noted limitation of this port). */
#include <stdio.h>
#ifndef REGTEST
static unsigned int _pdclib_tmpcounter = 0;
FILE * tmpfile( void )
{
    char name[ 16 ];
    unsigned int i;
    for ( i = 0; i < 1000; ++i )
    {
        unsigned int n = ++_pdclib_tmpcounter;
        name[ 0 ] = 'P'; name[ 1 ] = 'D'; name[ 2 ] = 'T';
        name[ 3 ] = ( char )( '0' + ( n / 100 ) % 10 );
        name[ 4 ] = ( char )( '0' + ( n / 10 ) % 10 );
        name[ 5 ] = ( char )( '0' + n % 10 );
        name[ 6 ] = '.'; name[ 7 ] = 'T'; name[ 8 ] = 'M'; name[ 9 ] = 'P';
        name[ 10 ] = '\0';
        {
            FILE * probe = fopen( name, "r" );
            if ( probe == NULL )
                return fopen( name, "wb+" );
            fclose( probe );
        }
    }
    return NULL;
}
#endif
