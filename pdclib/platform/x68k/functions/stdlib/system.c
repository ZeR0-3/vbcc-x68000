/* system - X68000 stub (DOS _EXEC chaining is future work). */
#include <stdlib.h>
#ifndef REGTEST
int system( const char * string )
{
    if ( string == NULL )
        return 0;   /* no command processor assumed available via this stub */
    return -1;
}
#endif
