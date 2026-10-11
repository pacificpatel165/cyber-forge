/* runlog_fixed.c — the corrected version of runlog.c.
 * Fixes: absolute path to the binary, no shell, and we drop privileges
 * we don't need. This is how a SUID helper should be written if it must
 * exist at all. */
#include <unistd.h>
#include <stdlib.h>
int main(void) {
    /* Drop root as early as possible if we don't truly need it. */
    if (setuid(getuid()) != 0) return 1;
    char *argv[] = { "/usr/bin/cat", "/var/log/app.log", NULL };
    char *envp[] = { NULL };                 /* scrub the environment */
    execve("/usr/bin/cat", argv, envp);      /* absolute path, no shell */
    return 1;
}
