/* RM.X - tiny remove() helper for vc's -rm on Human68k.
   COMMAND.X's DEL cannot cope with the quoted filenames vc passes
   ("HELLO.asm"), but a .X program's argv parser strips the quotes. */
#include <stdio.h>
int main(int argc, char **argv)
{
    if (argc < 2) return 1;
    return remove(argv[1]) ? 1 : 0;
}
