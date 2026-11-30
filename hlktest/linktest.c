#include <stdio.h>
extern void pcm8a_vsyncint_on(void);
extern void pcm8a_vsyncint_off(void);
int main(void) {
    printf("pcm8a_on=%lx off=%lx\n", (unsigned long)pcm8a_vsyncint_on,
           (unsigned long)pcm8a_vsyncint_off);
    return 0;
}
