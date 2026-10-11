/* whoami_suid.c — teaching aid for Week 3.
 * Prints the real vs effective UID so you can SEE what the SUID bit does.
 * Build:  gcc whoami_suid.c -o whoami_suid
 * Make SUID-root: chown root:root whoami_suid && chmod 4755 whoami_suid
 * Run as a normal user and watch euid become 0. */
#include <stdio.h>
#include <unistd.h>
#include <sys/types.h>

int main(void) {
    printf("real uid (who launched me) : %d\n", (int)getuid());
    printf("effective uid (my power)   : %d\n", (int)geteuid());
    if (geteuid() == 0 && getuid() != 0)
        printf(">> The SUID bit gave me root power without my caller being root.\n");
    return 0;
}
