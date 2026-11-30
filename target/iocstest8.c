/* iocstest8.c - GPALET display test with primary-color words:
   pal2=blue word, pal3=red word, pal4=green word; three bands.
   Readback included. Channel energies per band decide the verdict. */
#include <stdio.h>
#include <iocs.h>

#define PALRAM ((volatile unsigned short *)0xE82000)

int main(void)
{
    struct iocs_fillptr fill;
    unsigned short r2, r3, r4;
    long ssp;

    _iocs_crtmod(12);
    _iocs_g_clr_on();
    _iocs_gpalet(2, 0x003E);   /* blue  */
    _iocs_gpalet(3, 0x07C0);   /* red   */
    _iocs_gpalet(4, 0xF800);   /* green */

    ssp = _iocs_b_super(0);
    r2 = PALRAM[2]; r3 = PALRAM[3]; r4 = PALRAM[4];
    _iocs_b_super((int)ssp);

    fill.y1 = 100; fill.y2 = 300;
    fill.x1 = 20;  fill.x2 = 140; fill.color = 2;
    _iocs_fill(&fill);
    fill.x1 = 180; fill.x2 = 300; fill.color = 3;
    _iocs_fill(&fill);
    fill.x1 = 340; fill.x2 = 460; fill.color = 4;
    _iocs_fill(&fill);

    while (_iocs_b_keysns() == 0) {
    }
    _iocs_b_keyinp();

    _iocs_crtmod(16);
    _iocs_g_clr_on();
    printf("gpalet rb: %04x %04x %04x\n", r2, r3, r4);
    printf("IOCS GPALET8 DONE\n");
    return 0;
}
