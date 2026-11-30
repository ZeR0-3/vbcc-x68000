/* timespec_get - X68000: built on time(). */
#include <time.h>
#ifndef REGTEST
int timespec_get( struct timespec * ts, int base )
{
    if ( base == TIME_UTC )
    {
        time_t t = time( NULL );
        if ( t == ( time_t )-1 )
            return 0;
        ts->tv_sec = t;
        ts->tv_nsec = 0;
        return base;
    }
    return 0;
}
#endif
