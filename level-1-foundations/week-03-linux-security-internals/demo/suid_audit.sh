#!/usr/bin/env bash
# suid_audit.sh — read-only Linux privilege auditor (Week 3, Part D).
# Lists every SUID/SGID file and every file capability, and flags anything
# not on a known-good baseline. Read-only: it changes nothing.
set -euo pipefail

# A conservative baseline of SUID/SGID binaries expected on a stock Ubuntu.
BASELINE="/usr/bin/passwd /usr/bin/sudo /usr/bin/su /usr/bin/mount /usr/bin/umount
/usr/bin/chsh /usr/bin/chfn /usr/bin/gpasswd /usr/bin/newgrp /usr/bin/pkexec
/usr/lib/dbus-1.0/dbus-daemon-launch-helper /usr/lib/openssh/ssh-keysign
/usr/bin/fusermount3 /usr/bin/fusermount
/usr/bin/chage /usr/bin/expiry /usr/bin/crontab /usr/bin/wall /usr/bin/ssh-agent /usr/bin/write
/usr/sbin/pam_extrausers_chkpwd /usr/sbin/unix_chkpwd"

# Normalise the baseline to a single space-delimited line so matching works
# regardless of the newlines in the list above.
BASELINE_FLAT=" $(printf '%s' "$BASELINE" | tr '\n' ' ') "
in_baseline() { case "$BASELINE_FLAT" in *" $1 "*) return 0;; *) return 1;; esac; }

echo "== SUID / SGID files =="
printf '%-45s %-10s %s\n' "PATH" "MODE" "STATUS"
while IFS= read -r f; do
  [ -n "$f" ] || continue
  mode=$(stat -c '%A' "$f" 2>/dev/null || echo '?')
  if in_baseline "$f"; then status="ok (baseline)"; else status=">>> NOT in baseline — review"; fi
  printf '%-45s %-10s %s\n' "$f" "$mode" "$status"
done < <(find / -perm /6000 -type f 2>/dev/null | sort)

echo
echo "== File capabilities =="
caps=$(getcap -r / 2>/dev/null || true)
if [ -z "$caps" ]; then
  echo "(none found)"
else
  echo "$caps" | while read -r line; do
    echo ">>> $line  — confirm this binary should hold this capability"
  done
fi

echo
echo "Done. For every '>>> NOT in baseline' or capability line, decide:"
echo "  - Is there a legitimate reason this file runs with extra privilege?"
echo "  - If YES -> add it to the BASELINE list above, so it stops being flagged."
echo "  - If NO  -> REMOVE the privilege:"
echo "               chmod u-s <file>   # drops the SUID bit"
echo "               setcap -r <file>   # drops all file capabilities"
