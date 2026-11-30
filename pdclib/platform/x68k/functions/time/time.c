/* time - X68000 / Human68k.
   Uses DOS _GETDATE/_GETTIME packed formats (documented MS-DOS-style
   packing; to be verified against a real clock reading):
     GETTIME: hour<<11 | min<<5 | sec/2
     GETDATE: (year-1980)<<9 | month<<5 | day
*/
#include <time.h>
#ifndef REGTEST
extern long dos_gettime( void );
extern long dos_getdate( void );
static const short _pdclib_days_in_month[ 12 ] =
    { 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31 };
time_t time( time_t * timer )
{
    long d = dos_getdate();
    long t = dos_gettime();
    int year = ( int )( ( d >> 9 ) & 0x7f ) + 1980;
    int mon  = ( int )( ( d >> 5 ) & 0x0f );
    int day  = ( int )( d & 0x1f );
    int hour = ( int )( ( t >> 11 ) & 0x1f );
    int min  = ( int )( ( t >> 5 ) & 0x3f );
    int sec  = ( int )( t & 0x1f ) * 2;
    long days = 0;
    int y, m;
    for ( y = 1970; y < year; ++y )
        days += ( ( y % 4 == 0 && y % 100 != 0 ) || y % 400 == 0 ) ? 366 : 365;
    for ( m = 1; m < mon; ++m )
    {
        days += _pdclib_days_in_month[ m - 1 ];
        if ( m == 2 && ( ( year % 4 == 0 && year % 100 != 0 ) || year % 400 == 0 ) )
            days += 1;
    }
    days += day - 1;
    {
        time_t rc = ( time_t )( days * 86400L + hour * 3600L + min * 60L + sec );
        if ( timer != NULL )
            *timer = rc;
        return rc;
    }
}
#endif
