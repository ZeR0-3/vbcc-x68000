/* getenv - X68000 stub (environment access via base page is future work). */
#include <stdlib.h>
#ifndef REGTEST
char * getenv( const char * name )
{
    ( void )name;
    return NULL;
}
#endif
