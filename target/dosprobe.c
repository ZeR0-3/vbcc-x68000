/* DOS struct layout probe: prints sizeof + member offsets (decimal).
   Compile with gcc (packed originals = ground truth) and with vbcc
   (generated dos.h) and diff the outputs. */
#ifdef GCCPROBE
#include <x68k/dos.h>
#else
#include <dos.h>
#endif

static void pc(int c) { _dos_putchar(c); }
static void ps(const char *s) { while (*s) pc(*s++); }
static void pd(unsigned long v) {
    char b[12]; int i = 0;
    if (!v) { pc('0'); return; }
    while (v) { b[i++] = (char)('0' + (v % 10)); v /= 10; }
    while (i) pc(b[--i]);
}
static void sp(void) { pc(' '); }
static void nl(void) { pc('\r'); pc('\n'); }
#define OFF(s, m, v) ps(#m "="); pd((unsigned long)((char *)&(v.m) - (char *)&v)); sp()
#define SZ(s, v) ps(#s "="); pd((unsigned long)sizeof(v)); sp()

static struct dos_inpptr p_inp;
static struct dos_nameckbuf p_nck;
static union dos_fcb p_fcb;
static struct dos_indos p_ind;
static struct dos_psp p_psp;
static struct dos_namestbuf p_nst;
static struct dos_freeinf p_fri;
static struct dos_dpbptr p_dpb;
static struct dos_filbuf p_fil;
static struct dos_exfilbuf p_exf;
static struct dos_dregs p_drg;
static struct dos_prcptr p_prp;

int main(void) {
    SZ(dos_inpptr, p_inp); nl();
    SZ(dos_nameckbuf, p_nck);
    OFF(dos_nameckbuf, path, p_nck); OFF(dos_nameckbuf, name, p_nck);
    OFF(dos_nameckbuf, ext, p_nck); nl();
    SZ(dos_fcb, p_fcb);
    ps("chr.name1="); pd((unsigned long)((char *)&p_fcb.chr.name1 - (char *)&p_fcb)); sp();
    ps("blk.fileptr="); pd((unsigned long)((char *)&p_fcb.blk.fileptr - (char *)&p_fcb)); sp();
    ps("blk.iobuf="); pd((unsigned long)((char *)&p_fcb.blk.iobuf - (char *)&p_fcb)); sp();
    ps("blk.size="); pd((unsigned long)((char *)&p_fcb.blk.size - (char *)&p_fcb)); sp();
    nl();
    SZ(dos_indos, p_ind); OFF(dos_indos, wkcurdrv, p_ind); nl();
    SZ(dos_psp, p_psp);
    OFF(dos_psp, comline, p_psp); OFF(dos_psp, exe_path, p_psp);
    OFF(dos_psp, exe_name, p_psp); nl();
    SZ(dos_namestbuf, p_nst);
    OFF(dos_namestbuf, path, p_nst); OFF(dos_namestbuf, name2, p_nst); nl();
    SZ(dos_freeinf, p_fri); nl();
    SZ(dos_dpbptr, p_dpb);
    OFF(dos_dpbptr, driver, p_dpb); OFF(dos_dpbptr, next, p_dpb);
    OFF(dos_dpbptr, dirfat, p_dpb); OFF(dos_dpbptr, dirbuf, p_dpb); nl();
    SZ(dos_filbuf, p_fil);
    OFF(dos_filbuf, dirsec, p_fil); OFF(dos_filbuf, filename, p_fil);
    OFF(dos_filbuf, atr, p_fil); OFF(dos_filbuf, filelen, p_fil);
    OFF(dos_filbuf, name, p_fil); nl();
    SZ(dos_exfilbuf, p_exf);
    OFF(dos_exfilbuf, filelen, p_exf); OFF(dos_exfilbuf, drive, p_exf);
    OFF(dos_exfilbuf, path, p_exf); nl();
    SZ(dos_dregs, p_drg);
    OFF(dos_dregs, a0, p_drg); OFF(dos_dregs, a6, p_drg); nl();
    SZ(dos_prcptr, p_prp);
    OFF(dos_prcptr, psp_id, p_prp); OFF(dos_prcptr, buf_ptr, p_prp);
    OFF(dos_prcptr, wait_time, p_prp); nl();
    ps("DOSPROBE END"); nl();
    return 0;
}
