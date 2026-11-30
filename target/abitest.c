extern long extfn(int fd, const char *buf, long len);
long callit(const char *s)
{
  return extfn(1, s, 42L);
}
int getval(void) { return 7; }
