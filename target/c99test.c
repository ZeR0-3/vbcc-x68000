// C99 syntax test: gcc 2.9 rejects all of this, vbcc accepts it.
int puts(const char *s);
int putchar(int c);

static void printnum(long v)
{
    char buf[12];
    int i = 0;
    if (v == 0) { putchar('0'); return; }
    while (v > 0) { buf[i++] = (char)('0' + (v % 10)); v /= 10; }
    while (i > 0) putchar(buf[--i]);
}

int main(void)
{
    // declaration inside for-init + mixed declarations
    long sum = 0;
    for (int i = 1; i <= 10; i++)
        sum += i;
    puts("sum="); printnum(sum); puts("\n");

    long long big = 5000000000LL;   // long long literal + arithmetic
    long low = (long)(big & 0xFFFFFFFFLL);
    puts("ll="); printnum(low); puts("\n");

    int arr[5] = { [2] = 7, [4] = 9 };  // designated initializers
    puts("d="); printnum(arr[2] + arr[4]); puts("\n");

    int x = 5;
    int y = (x > 3) ? 1 : 0;   // declaration after statement
    puts("y="); printnum(y); puts("\n");
    puts("C99 OK\n");
    return 0;
}
