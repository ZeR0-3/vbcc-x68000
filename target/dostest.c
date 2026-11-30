/* Functional test for the generated DOS wrapper library (doslib.o).
   Exercises: plain calls, file I/O, memory, search (incl. the bit-31
   "ex" variant), NAMECK, CHMOD, SUPER stack-switch, and the EXEC
   family (movem register preservation).  Prints via PDClib printf,
   which itself runs on the _dos_* aliases -- a built-in regression
   for the ex-doswrap.o symbol set. */
#include <stdio.h>
#include <string.h>
#include <dos.h>

static char buf[256];
static char rdbuf[64];
static struct dos_freeinf fri;
static struct dos_nameckbuf nck;
static struct dos_exfilbuf exf;

int main(void) {
    int v = _dos_vernum();
    int drv = _dos_curdrv();
    int d = _dos_getdate(), t = _dos_gettime();
    int rc, fd;
    void *mem;
    static const char msg[] = "DOSLIB WRITE TEST 12345";
    static struct dos_comline cmdline;

    printf("VERNUM=%04x CURDRV=%d\n", v, drv);
    printf("DATE=%04d-%02d-%02d TIME=%02d:%02d:%02d\n",
           1980 + ((d >> 9) & 0x7f), (d >> 5) & 0xf, d & 0x1f,
           (t >> 11) & 0x1f, (t >> 5) & 0x3f, (t & 0x1f) * 2);

    rc = _dos_dskfre(0, &fri);
    printf("DSKFRE rc=%d free=%u max=%u sec=%u byte=%u\n",
           rc, fri.free, fri.max, fri.sec, fri.byte);

    fd = _dos_create("DOSTEST.DAT", 0x20);
    printf("CREATE fd=%d\n", fd);
    rc = _dos_write(fd, (void *)msg, (long)sizeof(msg));
    printf("WRITE rc=%d\n", rc);
    rc = _dos_seek(fd, 0, 0);
    memset(rdbuf, 0, sizeof(rdbuf));
    rc = _dos_read(fd, rdbuf, (long)sizeof(msg));
    printf("READ rc=%d match=%d\n", rc, strcmp(rdbuf, msg) == 0);
    _dos_close(fd);

    rc = _dos_chmod("DOSTEST.DAT", -1);
    printf("CHMOD get=%02x\n", rc & 0xff);

    rc = _dos_nameck("DOSTEST.DAT", &nck);
    printf("NAMECK rc=%d drv=%s path=%s name=%s ext=%s\n",
           rc, nck.drive, nck.path, nck.name, nck.ext);

    rc = _dos_exfiles(&exf, "*.X", -1);
    printf("EXFILES rc=%d name=%s len=%u\n", rc, exf.name,
           (unsigned)exf.filelen);

    mem = _dos_malloc(4096);
    printf("MALLOC ptr=%lx\n", (unsigned long)mem);
    if (mem) {
        rc = _dos_setblock(mem, 8192);
        printf("SETBLOCK rc=%d\n", rc);
        rc = _dos_mfree(mem);
        printf("MFREE rc=%d\n", rc);
    }

    rc = _dos_curdir(0, buf);
    printf("CURDIR rc=%d path=[%s]\n", rc, buf);

    {
        long ssp = _dos_super(0);
        printf("SUPER in=%lx\n", (unsigned long)ssp);
        _dos_super((int)ssp);
        printf("SUPER OUT OK\n");
    }

    cmdline.len = 0;
    rc = _dos_loadexec("HELLO.X", &cmdline, 0);
    printf("LOADEXEC rc=%d\n", rc);

    rc = _dos_delete("DOSTEST.DAT");
    printf("DELETE rc=%d\n", rc);
    printf("DOSTEST DONE\n");
    return 0;
}
