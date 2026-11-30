/* clock - X68000: derived from time() (coarse, 2-second resolution). */
#include <time.h>
#ifndef REGTEST
clock_t clock( void )
{
    time_t t = time( NULL );
    if ( t == ( time_t )-1 )
        return ( clock_t )-1;
    return ( clock_t )( ( unsigned long )t % 2000000000UL );
}
#endif
