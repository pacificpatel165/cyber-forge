/* runlog.c — DELIBERATELY VULNERABLE teaching aid for Week 3, Part C.
 * It is SUID-root and runs 'cat' BY NAME, trusting the caller's PATH.
 * That single mistake (SUID + relative program name + inherited PATH)
 * is a classic Linux privilege-escalation pattern. You build it only to
 * SEE the flaw and then FIX it. Never ship code like this.
 * Build: gcc runlog.c -o runlog ; chown root:root runlog ; chmod 4755 runlog */
#include <stdlib.h>
int main(void) {
    /* BUG: 'cat' has no absolute path, so PATH decides which 'cat' runs. */
    return system("cat /var/log/app.log");
}
