/* Minimal no-op pthread.h for dlmalloc under the x68k PDClib build.
   Human68k is single-threaded here, so mutexes are no-ops. */
#ifndef _PDCLIB_X68K_PTHREAD_H
#define _PDCLIB_X68K_PTHREAD_H
typedef struct { long _dummy; } pthread_mutex_t;
typedef struct { long _dummy; } pthread_mutexattr_t;
#define PTHREAD_MUTEX_INITIALIZER { 0 }
static int pthread_mutex_init( pthread_mutex_t * m, const pthread_mutexattr_t * a ) { ( void )m; ( void )a; return 0; }
static int pthread_mutex_lock( pthread_mutex_t * m ) { ( void )m; return 0; }
static int pthread_mutex_trylock( pthread_mutex_t * m ) { ( void )m; return 0; }
static int pthread_mutex_unlock( pthread_mutex_t * m ) { ( void )m; return 0; }
static int pthread_mutex_destroy( pthread_mutex_t * m ) { ( void )m; return 0; }
#endif
static int pthread_mutexattr_init( pthread_mutexattr_t * a ) { ( void )a; return 0; }
static int pthread_mutexattr_destroy( pthread_mutexattr_t * a ) { ( void )a; return 0; }
static int pthread_mutexattr_settype( pthread_mutexattr_t * a, int t ) { ( void )a; ( void )t; return 0; }
