/* Ground-truth probe: same calls via elf2x68k libx68k genuine inlines. */
#include <x68k/dos.h>

static void pc(int c) { _dos_putchar(c); }
static void ps(const char *s) { while (*s) pc(*s++); }
static void pd(unsigned long v) {
    char b[12]; int i = 0;
    if (!v) { pc('0'); return; }
    while (v) { b[i++] = (char)('0' + (v % 10)); v /= 10; }
    while (i) pc(b[--i]);
}
static void px(unsigned long v) {
    int i; pc('0'); pc('x');
    for (i = 28; i >= 0; i -= 4) {
        int n = (int)((v >> i) & 0xf);
        pc(n < 10 ? '0' + n : 'a' + n - 10);
    }
}
static void nl(void) { pc('\r'); pc('\n'); }
static struct dos_comline cmd;

int main(void) {
    void *mem;
    int rc;
    ps("VERNUM="); px((unsigned long)_dos_vernum()); nl();
    mem = _dos_malloc(4096);
    ps("MALLOC="); px((unsigned long)mem); nl();
    if (mem) {
        rc = _dos_setblock(mem, 8192);
        ps("SETBLOCK="); pd((unsigned long)rc); nl();
        rc = _dos_mfree(mem);
        ps("MFREE="); pd((unsigned long)rc); nl();
    }
    cmd.len = 0;
    rc = _dos_loadexec("HELLO.X", &cmd, 0);
    ps("LOADEXEC="); pd((unsigned long)rc); nl();
    ps("GCCPROBE2 END"); nl();
    return 0;
}
