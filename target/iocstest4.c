/* iocstest4.c - isolate the palette question:
   write graphic palette RAM directly in supervisor mode (win17-style),
   bypassing GPALET, and read back both ways. */
#include <stdio.h>
#include <iocs.h>

#define PALRAM ((volatile unsigned short *)0xE82000)

int main(void)
{
    struct iocs_fillptr fill;
    unsigned short r1, r2, r3;
    long ssp;
    int i;

    _iocs_crtmod(12);
    _iocs_g_clr_on();

    ssp = _iocs_b_super(0);
    PALRAM[1] = 0xFFFF;
    PALRAM[2] = 0x83E0;
    PALRAM[3] = 0xFFE0;
    r1 = PALRAM[1]; r2 = PALRAM[2]; r3 = PALRAM[3];
    _iocs_b_super((int)ssp);

    fill.y1 = 40; fill.y2 = 120;
    fill.x1 = 40;  fill.x2 = 200; fill.color = 2;
    _iocs_fill(&fill);
    fill.x1 = 240; fill.x2 = 400; fill.color = 3;
    _iocs_fill(&fill);
    fill.x1 = 40;  fill.x2 = 200; fill.y1 = 160; fill.y2 = 240; fill.color = 1;
    _iocs_fill(&fill);

    while (_iocs_b_keysns() == 0) {
    }
    _iocs_b_keyinp();

    _iocs_crtmod(16);
    _iocs_g_clr_on();
    printf("direct pal readback: %04x %04x %04x\n", r1, r2, r3);
    printf("IOCS PAL TEST DONE\n");
    (void)i;
    return 0;
}
