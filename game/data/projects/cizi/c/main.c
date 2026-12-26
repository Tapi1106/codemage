#include <stdio.h>
#include <string.h>

#include "commands.h"

int main(void)
{
    /* The schedule is large, so it does not live on the stack. */
    static Schedule day;
    char line[256];

    while (fgets(line, sizeof line, stdin) != NULL) {
        if (strchr(line, '\n') == NULL && !feof(stdin)) {
            /* No command is this long: drop the rest of the line. */
            int c;
            while ((c = getchar()) != '\n' && c != EOF) {
            }
            puts("chyba");
        } else if (!execute(&day, line)) {
            break;
        }
    }
    return 0;
}
