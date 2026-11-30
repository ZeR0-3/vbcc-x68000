/* iocstest6.c - GPALET in isolation: set two entries via IOCS GPALET,
   read back palette RAM directly, fill two bands. No sprite calls. */
#include <stdio.h>
#include <iocs.h>

#define PALRAM ((volatile unsigned short *)0xE82000)

int main(void)
{
    struct iocs_fillptr fill;
    unsigned short r2, r3;
    long ssp;

    _iocs_crtmod(12);
    _iocs_g_clr_on();
    _iocs_gpalet(2, 0xF800);   /* green word */
    _iocs_gpalet(3, 0x07C0);   /* red word   */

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
    printf("gpalet readback: pal2=%04x pal3=%04x\n", r2, r3);
    printf("IOCS GPALET TEST DONE\n");
    return 0;
}
