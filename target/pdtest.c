#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main( void )
{
    char buf[ 64 ];
    char * p;
    FILE * f;
    long pos;
    int fails = 0;

    printf( "val=%d str=%s hex=%x\n", 42, "abc", 255 );
    printf( "f=%f e=%e\n", 3.25, 0.5 );

    sprintf( buf, "n=%d", 1234 );
    if ( strcmp( buf, "n=1234" ) != 0 ) { printf( "SPRINTF NG: %s\n", buf ); fails++; }

    p = ( char * )malloc( 64 );
    if ( p == NULL ) { printf( "MALLOC NG\n" ); fails++; }
    else {
        strcpy( p, "hello pdclib" );
        if ( strlen( p ) != 12 ) { printf( "STRLEN NG\n" ); fails++; }
        free( p );
    }

    f = fopen( "PDTEST.TXT", "w" );
    if ( f == NULL ) { printf( "FOPEN W NG\n" ); fails++; }
    else {
        fprintf( f, "line1 %d\n", 777 );
        fclose( f );
    }
    f = fopen( "PDTEST.TXT", "r" );
    if ( f == NULL ) { printf( "FOPEN R NG\n" ); fails++; }
    else {
        if ( fgets( buf, sizeof( buf ), f ) == NULL ) { printf( "FGETS NG\n" ); fails++; }
        else if ( strcmp( buf, "line1 777\n" ) != 0 ) { printf( "READBACK NG: %s", buf ); fails++; }
        fseek( f, 0L, SEEK_END );
        pos = ftell( f );
        if ( pos != 10L ) { printf( "FTELL NG: %ld\n", pos ); fails++; }
        fclose( f );
    }
    remove( "PDTEST.TXT" );

    if ( fails == 0 )
        printf( "PDCLIB ALL OK\n" );
    else
        printf( "PDCLIB FAILS=%d\n", fails );
    return fails;
}
