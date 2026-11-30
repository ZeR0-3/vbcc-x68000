/* iocstest2.c - diagnostic version: capture IOCS return codes and
   read back the graphic palette RAM (via B_SUPER) after GPALET calls. */
#include <stdio.h>
#include <iocs.h>

static unsigned char pat[128];
static volatile unsigned short *palram = (volatile unsigned short *)0xE82000;

int main(void)
{
    struct iocs_fillptr fill;
    int r_init, r_defcg, r_reg0, r_reg1, r_on;
    int x = -1, y = -1, code = -1, prw = -1, r_gt;
    unsigned short p0, p1, p2, p3;
    long ssp;
    int i;

    _iocs_crtmod(12);
    _iocs_g_clr_on();
    _iocs_gpalet(1, 0xFFFF);
    _iocs_gpalet(2, 0x83E0);
    _iocs_gpalet(3, 0xFFE0);

    fill.x1 = 40; fill.y1 = 40; fill.x2 = 200; fill.y2 = 120; fill.color = 2;
    _iocs_fill(&fill);

    for (i = 0; i < 128; i++)
        pat[i] = (unsigned char)((i & 2) ? 0x33 : 0x11);
    r_init = _iocs_sp_init();
    r_defcg = _iocs_sp_defcg(0, 1, pat);
    for (i = 1; i < 16; i++) {
        _iocs_spalet(i, 0, 0xFFFF);
        _iocs_spalet(i, 1, 0xFFE0);
    }
    r_reg0 = _iocs_sp_regst(0, 0, 100, 100, 0x000, 0);
    r_reg1 = _iocs_sp_regst(1, 0, 150, 150, 0x100, 0);
    r_on = _iocs_sp_on();
    r_gt = _iocs_sp_reggt(0, &x, &y, &code, &prw);

    ssp = _iocs_b_super(0);
    p0 = palram[0]; p1 = palram[1]; p2 = palram[2]; p3 = palram[3];
    _iocs_b_super((int)ssp);

    while (_iocs_b_keysns() == 0) {
    }
    _iocs_b_keyinp();

    _iocs_sp_off();
    _iocs_crtmod(16);
    _iocs_g_clr_on();
    printf("pal RAM: %04x %04x %04x %04x\n", p0, p1, p2, p3);
    printf("sp_init=%d defcg=%d reg0=%d reg1=%d on=%d\n",
           r_init, r_defcg, r_reg0, r_reg1, r_on);
    printf("reggt=%d x=%d y=%d code=%d prw=%d\n", r_gt, x, y, code, prw);
    printf("IOCS DIAG DONE\n");
    return 0;
}
