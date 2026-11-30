/* iocstest5.c - palette ground truth in one run:
   direct-write 8 known palette words, fill 8 bands, read back
   palette RAM and GVRAM codes (via POINT), screenshot, print. */
#include <stdio.h>
#include <iocs.h>

#define PALRAM ((volatile unsigned short *)0xE82000)
#define RGB(r, g, b) (((g) << 11) | ((r) << 6) | ((b) << 1))

static const unsigned short words[8] = {
    0x0001,                 /* black (raw!=0 so opaque) */
    RGB(31, 0, 0),          /* red    */
    RGB(0, 31, 0),          /* green  */
    RGB(0, 0, 31),          /* blue   */
    RGB(31, 31, 31),        /* white  */
    RGB(31, 31, 0),         /* yellow */
    0x83E0,                 /* mystery A */
    0xFFE0                  /* mystery B */
};

int main(void)
{
    struct iocs_fillptr fill;
    struct iocs_pointptr pt;
    unsigned short rb[8];
    int codes[8];
    long ssp;
    int i;

    _iocs_crtmod(12);
    _iocs_g_clr_on();

    ssp = _iocs_b_super(0);
    for (i = 0; i < 8; i++)
        PALRAM[i] = words[i];
    for (i = 0; i < 8; i++)
        rb[i] = PALRAM[i];
    _iocs_b_super((int)ssp);

    fill.y1 = 100; fill.y2 = 300;
    for (i = 0; i < 8; i++) {
        fill.x1 = (short)(16 + i * 60);
        fill.x2 = (short)(16 + i * 60 + 40);
        fill.color = (iocs_color_t)i;
        _iocs_fill(&fill);
    }
    for (i = 0; i < 8; i++) {
        pt.x = (short)(16 + i * 60 + 20);
        pt.y = 200;
        pt.color = 0;
        _iocs_point(&pt);
        codes[i] = pt.color;
    }

    while (_iocs_b_keysns() == 0) {
    }
    _iocs_b_keyinp();

    _iocs_crtmod(16);
    _iocs_g_clr_on();
    printf("pal readback:");
    for (i = 0; i < 8; i++)
        printf(" %04x", rb[i]);
    printf("\npoint codes:");
    for (i = 0; i < 8; i++)
        printf(" %d", codes[i]);
    printf("\nIOCS PAL5 DONE\n");
    return 0;
}
