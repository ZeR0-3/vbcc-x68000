/* stdbool.h override for vbcc 0.9i (x68k PDClib build).
   vbcc cannot declare block-scope _Bool variables (warning 216 /
   error 82), so PDClib is built with bool as unsigned char.
   All translation units use this header consistently. */
#ifndef _PDCLIB_X68K_STDBOOL_H
#define _PDCLIB_X68K_STDBOOL_H
#define bool unsigned char
#define true 1
#define false 0
#define __bool_true_false_are_defined 1
#endif
