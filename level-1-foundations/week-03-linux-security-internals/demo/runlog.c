/* runlog.c — DELIBERATELY VULNERABLE teaching aid for Week 3, Part C.
 * SUID-root, and runs 'cat' BY A BARE NAME via execlp(), which searches $PATH —
 * so the caller's PATH decides which 'cat' runs, as root. That single mistake
 * (SUID + relative program name + inherited PATH) is a classic Linux
 * privilege-escalation pattern (CWE-426). Build only to SEE the flaw and FIX it.
 *
 * Why execlp() and NOT system("cat ..."): on Debian/Ubuntu /bin/sh is dash,
 * which DROPS setuid privileges on startup, so a system() version self-mitigates
 * (the child runs as the real user, not root). A direct exec preserves the euid,
 * which is the realistic exploitable case. Never ship code like this.
 * Build: gcc runlog.c -o runlog ; chown root:root runlog ; chmod 4755 runlog */
#include <unistd.h>
int main(void) {
    /* BUG: 'cat' is a bare name, so PATH decides which 'cat' runs — as root. */
    execlp("cat", "cat", "/var/log/app.log", (char *)NULL);
    return 1;
}
