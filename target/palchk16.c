/* palchk.c - minimal GPALET cross-check (no PDClib, B_PRINT output).
   GPALET pal2=blue word, pal3=red word; readback via B_SUPER;
   fill two bands; wait key; restore; print readback. */
#include <iocs.h>

#define PALRAM ((volatile unsigned short *)0xE82000)

static void hex4(char *p, unsigned v)
{
    static const char h[] = "0123456789abcdef";
    p[0] = h[(v >> 12) & 15];
    p[1] = h[(v >> 8) & 15];
    p[2] = h[(v >> 4) & 15];
    p[3] = h[v & 15];
}

int main(void)
{
    struct iocs_fillptr fill;
    static char buf[64];
    unsigned short r2, r3;
    long ssp;
    int i;

    _iocs_crtmod(16);
    _iocs_g_clr_on();
    _iocs_gpalet(2, 0x003E);   /* blue word */
    _iocs_gpalet(3, 0x07C0);   /* red word  */

    ssp = _iocs_b_super(0);
    r2 = PALRAM[2];
    r3 = PALRAM[3];
    _iocs_b_super((int)ssp);

    fill.y1 = 100; fill.y2 = 300;
    fill.x1 = 40;  fill.x2 = 200; fill.color = 2;
    _iocs_fill(&fill);
    fill.x1 = 280; fill.x2 = 440; fill.color = 3;
    _iocs_fill(&fill);

    while (_iocs_b_keysns() == 0) {
    }
    _iocs_b_keyinp();

    _iocs_crtmod(16);
    _iocs_g_clr_on();
    for (i = 0; i < 64; i++) buf[i] = 0;
    buf[0] = 'P'; buf[1] = 'A'; buf[2] = 'L'; buf[3] = '2'; buf[4] = '=';
    hex4(buf + 5, r2);
    buf[9] = ' '; buf[10] = 'P'; buf[11] = 'A'; buf[12] = 'L'; buf[13] = '3'; buf[14] = '=';
    hex4(buf + 15, r3);
    buf[19] = '\r'; buf[20] = '\n';
    _iocs_b_print(buf);
    _iocs_b_print("PALCHK16 DONE\r\n");
    return 0;
}
