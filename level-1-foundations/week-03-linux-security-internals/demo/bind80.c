/* bind80.c — teaching aid for Week 3, B2.
 * Tries to bind TCP port 80. Binding any port below 1024 is privileged:
 * it needs root OR the single capability CAP_NET_BIND_SERVICE. Unlike ping,
 * there is NO unprivileged escape hatch, so this cleanly shows a capability
 * gating one action. It binds and exits (doesn't listen), so re-runs don't clash.
 * Build: gcc bind80.c -o bind80 */
#include <stdio.h>
#include <string.h>
#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>
int main(void) {
    int s = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in a;
    memset(&a, 0, sizeof a);
    a.sin_family = AF_INET;
    a.sin_port   = htons(80);          /* a privileged port (<1024) */
    a.sin_addr.s_addr = INADDR_ANY;
    if (bind(s, (struct sockaddr *)&a, sizeof a) == 0) {
        printf("OK: bound privileged port 80\n");
        close(s);
        return 0;
    }
    perror("bind port 80 FAILED");     /* expect: Permission denied, without the capability */
    return 1;
}
