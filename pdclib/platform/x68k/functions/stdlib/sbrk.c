/* sbrk for dlmalloc - static arena implementation (X68000).
   The arena lives in BSS; 1 MiB is reserved for the heap. */
#include <stdint.h>
#include <stddef.h>
#define _PDCLIB_ARENA_SIZE ( 1024UL * 1024UL )
static char _PDCLib_arena[ _PDCLIB_ARENA_SIZE ];
static char * _PDCLib_break = 0;
void * sbrk( intptr_t increment )
{
    char * prev;
    if ( _PDCLib_break == 0 )
        _PDCLib_break = _PDCLib_arena;
    prev = _PDCLib_break;
    if ( increment >= 0 )
    {
        if ( ( unsigned long )( _PDCLIB_ARENA_SIZE - ( _PDCLib_break - _PDCLib_arena ) ) < ( unsigned long )increment )
            return ( void * )-1;
    }
    else
    {
        if ( ( _PDCLib_break - _PDCLib_arena ) < -increment )
            return ( void * )-1;
    }
    _PDCLib_break += increment;
    return prev;
}
