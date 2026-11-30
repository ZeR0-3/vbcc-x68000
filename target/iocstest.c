/* iocstest.c - smoke test for the vbcc IOCS wrapper library.
   Graphics fill/line/pset via IOCS + sprite via SP_INIT/DEFCG/REGST/ON.
   Waits for a key, then restores mode 16 and exits. */
#include <stdio.h>
#include <iocs.h>

static unsigned char pat[128]; /* 16x16 PCG, 4bpp */

int main(void)
{
    struct iocs_fillptr fill;
    struct iocs_lineptr line;
    struct iocs_psetptr ps;
    int i;

    printf("IOCS LIB TEST START\n");

    _iocs_crtmod(12);          /* 512x512, 16 colors, sprites usable */
    _iocs_g_clr_on();

    _iocs_gpalet(1, 0xFFFF);   /* white */
    _iocs_gpalet(2, 0x83E0);   /* red   */
    _iocs_gpalet(3, 0xFFE0);   /* yellow */

    fill.x1 = 40;  fill.y1 = 40;  fill.x2 = 200; fill.y2 = 120;
    fill.color = 2;
    _iocs_fill(&fill);

    line.x1 = 20;  line.y1 = 200; line.x2 = 300; line.y2 = 260;
    line.color = 1; line.linestyle = 0xFFFF;
    _iocs_line(&line);

    line.x1 = 20;  line.y1 = 260; line.x2 = 300; line.y2 = 200;
    _iocs_line(&line);

    ps.color = 3;
    for (i = 0; i < 60; i++) {
        ps.x = (short)(260 + i);
        ps.y = (short)(60 + i);
        _iocs_pset(&ps);
    }

    /* sprite: solid checker pattern, palette blocks 0 and 1 set alike */
    for (i = 0; i < 128; i++)
        pat[i] = (unsigned char)((i & 2) ? 0x33 : 0x11);
    _iocs_sp_init();
    _iocs_sp_defcg(0, 1, pat);
    for (i = 1; i < 16; i++) {
        _iocs_spalet(i, 0, 0xFFFF);        /* block 0: white */
        _iocs_spalet(i, 1, 0xFFE0);        /* block 1: yellow */
    }
    _iocs_spalet(3, 0, 0x83E0);            /* block 0 color 3: red */
    _iocs_spalet(3, 1, 0x83E0);            /* block 1 color 3: red */
    _iocs_sp_regst(0, 0, 100, 100, 0x000, 0);  /* PCG0, block 0 */
    _iocs_sp_regst(1, 0, 150, 150, 0x100, 0);  /* PCG0, block 1 */
    _iocs_sp_on();

    while (_iocs_b_keysns() == 0) {
        /* wait for key */
    }
    _iocs_b_keyinp();

    _iocs_sp_off();
    _iocs_crtmod(16);
    _iocs_g_clr_on();
    printf("IOCS LIB TEST DONE\n");
    return 0;
}
