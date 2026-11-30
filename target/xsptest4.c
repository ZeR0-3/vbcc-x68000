/* XSP on vbcc via the HLK->ELF converted XSP2lib.o.
   Adapted from the XSP_010 sample (yosshin4004/XSP, Apache 2.0):
   one sprite on screen, movable with the joystick, exit on key.
   Differences from the original: PDClib stdio, _iocs_* calls from
   iocslib, data files in the current directory, and a frame cap so
   the test can end on its own. */
#include <stdio.h>
#include <stdlib.h>
#include <iocs.h>
#include <dos.h>
#include <xsp2lib.h>

#define PCG_MAX 256

static char pcg_alt[PCG_MAX + 1];
static char pcg_dat[PCG_MAX * 128];
static unsigned short pal_dat[256];

int main(void) {
    int i, frames = 0; short lastset = -9, lastout = -9;
    FILE *fp;
    struct { short x, y, pt, info; } player;

    _iocs_crtmod(6);            /* 256x256, 16 colors, 31kHz */
    _iocs_sp_on();
    _iocs_bgctrlst(0, 0, 0);
    _iocs_bgctrlst(1, 1, 0);
    printf("XSP TEST: move with joystick, key to exit\n");
    _iocs_b_curoff();

    fp = fopen("PANEL.SP", "rb");
    if (fp == NULL) { _iocs_crtmod(16); printf("PANEL.SP open failed\n"); return 1; }
    fread(pcg_dat, 128, 256, fp);
    fclose(fp);

    fp = fopen("PANEL.PAL", "rb");
    if (fp == NULL) { _iocs_crtmod(16); printf("PANEL.PAL open failed\n"); return 1; }
    fread(pal_dat, 2, 256, fp);
    fclose(fp);

    for (i = 0; i < 256; i++)
        _iocs_spalet((i & 15) | (1 << 0x1F), i / 16, pal_dat[i]);

    xsp_on();
    xsp_pcgdat_set(pcg_dat, pcg_alt, sizeof(pcg_alt));
    printf("XSP ON OK\n");

    player.x = 0x88; player.y = 0x88; player.pt = 0; player.info = 0x013F;

    while (_dos_inpout(0xFF) == 0 && frames < 120) {
        int stk;
        { short r = xsp_vsync2(1); if (frames < 5) printf("vsync2[%d]=%d set=%d out=%d\n", frames, r, lastset, lastout); }
        stk = _iocs_joyget(0);
        if ((stk & 1) == 0 && player.y > 0x010) player.y -= 1;
        if ((stk & 2) == 0 && player.y < 0x100) player.y += 1;
        if ((stk & 4) == 0 && player.x > 0x010) player.x -= 1;
        if ((stk & 8) == 0 && player.x < 0x100) player.x += 1;
        lastset = xsp_set(player.x, player.y, player.pt, player.info);
        lastout = xsp_out();
        frames++;
    }

    printf("FRAMES=%d POS=%d,%d\n", frames, player.x, player.y);
    xsp_off();
    _iocs_crtmod(16);
    printf("XSP TEST DONE\n");
    return 0;
}
