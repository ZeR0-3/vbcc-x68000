/* iocstest7.c - map GPALET empirically: for each probe value X,
   GPALET(2, X), then dump palette entries 0..15. No graphics. */
#include <stdio.h>
#include <iocs.h>

#define PALRAM ((volatile unsigned short *)0xE82000)

static const unsigned short probe[6] = {
    0x0000, 0xFFFF, 0xF800, 0x07C0, 0x83E0, 0x1234
};

int main(void)
{
    unsigned short snap[16];
    long ssp;
    int i, j;

    _iocs_crtmod(12);
    _iocs_g_clr_on();

    for (i = 0; i < 6; i++) {
        _iocs_gpalet(2, probe[i]);
        ssp = _iocs_b_super(0);
        for (j = 0; j < 16; j++)
            snap[j] = PALRAM[j];
        _iocs_b_super((int)ssp);
        printf("X=%04x ->", probe[i]);
        for (j = 0; j < 16; j++)
            printf(" %04x", snap[j]);
        printf("\n");
    }
    _iocs_crtmod(16);
    _iocs_g_clr_on();
    printf("IOCS GPALET MAP DONE\n");
    return 0;
}
