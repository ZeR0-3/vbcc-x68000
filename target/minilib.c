/* Minimal libc subset for the vbcc X68000 PoC: puts/putchar on DOS _WRITE. */
long dos_write(long fd, const char *buf, long len);

static unsigned xstrlen(const char *s)
{
    unsigned n = 0;
    while (s[n])
        n++;
    return n;
}

int puts(const char *s)
{
    if (dos_write(1, s, (long)xstrlen(s)) < 0)
        return -1;
    if (dos_write(1, "\r\n", 2) < 0)
        return -1;
    return 0;
}

int putchar(int c)
{
    char ch = (char)c;
    if (c == '\n')
        dos_write(1, "\r", 1);
    return dos_write(1, &ch, 1) < 0 ? -1 : c;
}
