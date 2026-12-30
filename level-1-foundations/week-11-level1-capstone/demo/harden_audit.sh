#!/usr/bin/env bash
# harden_audit.sh — a READ-ONLY audit of a Linux host's hardening posture.
#
# It changes NOTHING. It checks the host against the capstone's ten domains,
# prints PASS / WARN / FAIL with a one-line fix for each, and scores the result.
# Runs fine on WSL2 Ubuntu (your Week-1 setup) or any Ubuntu host. Use sudo so it
# can read every file:
#     sudo bash harden_audit.sh
# On WSL2 the auditd domain is auto-SKIPPED (the WSL kernel ships no audit subsystem)
# and left OUT of the score, so your percentage reflects only what you can control.
# Force-skip it on any host with:  sudo SKIP_AUDITD=1 bash harden_audit.sh
# Inside the disposable lab container many checks WARN/FAIL (no systemd/ufw) — that's
# expected; this tool is meant for the host you hardened in 02-lab.md.

pass=0; warn=0; fail=0; skip=0
P(){ printf "  \033[32mPASS\033[0m  %s\n" "$1"; pass=$((pass+1)); }
W(){ printf "  \033[33mWARN\033[0m  %s\n     fix: %s\n" "$1" "$2"; warn=$((warn+1)); }
F(){ printf "  \033[31mFAIL\033[0m  %s\n     fix: %s\n" "$1" "$2"; fail=$((fail+1)); }
S(){ printf "  \033[36mSKIP\033[0m  %s\n     note: %s\n" "$1" "$2"; skip=$((skip+1)); }
H(){ printf "\n== %s ==\n" "$1"; }
have(){ command -v "$1" >/dev/null 2>&1; }
is_wsl(){ grep -qiE 'microsoft|wsl' /proc/version 2>/dev/null || [ -n "$WSL_DISTRO_NAME" ]; }

echo "================ host hardening audit — read-only ================"
echo "host: $(hostname)   kernel: $(uname -r)   date: $(date -u +%FT%TZ)"
is_wsl && echo "platform: WSL2 detected — the auditd domain is SKIPPED (not scored)"

H "1. Accounts & authentication  (Weeks 3, 6)"
if awk -F: '($2==""){n++} END{exit !n}' /etc/shadow 2>/dev/null; then
  F "account(s) with an EMPTY password field in /etc/shadow" "set or lock them: passwd -l <user>"
else P "no accounts with empty passwords"; fi
if awk -F: '($3==0 && $1!="root"){n++} END{exit !n}' /etc/passwd 2>/dev/null; then
  F "a non-root account has UID 0" "only root may be UID 0 — change the duplicate"
else P "only root has UID 0"; fi
perm=$(stat -c '%a' /etc/shadow 2>/dev/null)
if [ -n "$perm" ] && [ "$perm" -le 640 ] 2>/dev/null; then P "/etc/shadow perms are $perm (<=640)"
else W "/etc/shadow perms are ${perm:-unknown}" "chmod 640 /etc/shadow (or 600)"; fi

H "2. SSH daemon  (remote access)"
SSHD=/etc/ssh/sshd_config
if [ -f "$SSHD" ]; then
  grep -Eqi '^[[:space:]]*PermitRootLogin[[:space:]]+no' "$SSHD" \
    && P "SSH: PermitRootLogin no" || F "SSH permits root login" "set 'PermitRootLogin no' in $SSHD"
  grep -Eqi '^[[:space:]]*PasswordAuthentication[[:space:]]+no' "$SSHD" \
    && P "SSH: PasswordAuthentication no (keys only)" || W "SSH allows password auth" "use keys: 'PasswordAuthentication no'"
else W "no sshd_config found" "install/configure OpenSSH, or ignore if this host has no SSH"; fi

H "3. Host firewall  (attack surface)"
if have ufw && ufw status 2>/dev/null | grep -qi "Status: active"; then P "ufw is active"
elif have nft && nft list ruleset 2>/dev/null | grep -q 'hook input'; then P "nftables has an input policy"
elif have iptables && iptables -S 2>/dev/null | grep -q '^-P INPUT DROP'; then P "iptables default-drops INPUT"
elif is_wsl; then W "no firewall inside WSL (the Windows firewall is NOT checked by this script)" "check Windows Security > Firewall & network protection, or enable ufw here too"
else F "no active host firewall / default-deny found" "ufw default deny incoming; ufw allow <needed>; ufw enable"; fi

H "4. Patching"
if dpkg -l unattended-upgrades 2>/dev/null | grep -q '^ii'; then P "unattended-upgrades is installed"
else W "automatic security updates not configured" "apt install unattended-upgrades; dpkg-reconfigure -plow unattended-upgrades"; fi

H "5. Attack surface  (Week 10)"
if have ss; then
  n=$(ss -tlnH 2>/dev/null | wc -l)
  # Loopback = all of 127.0.0.0/8 (e.g. the DNS stub on 127.0.0.53) and ::1, with or without %interface.
  loop='^(127\.[0-9.]+|\[::1\]|\[::ffff:127\.[0-9.]+\])(%[^:]+)?:[0-9]+$'
  exposed=$(ss -tlnH 2>/dev/null | awk '{print $4}' | grep -Ev "$loop" | sort -u)
  pub=$(printf '%s' "$exposed" | grep -c .)
  echo "  listening TCP sockets: $n total, $pub on non-loopback addresses"
  [ "$pub" -gt 0 ] && printf '%s\n' "$exposed" | sed 's/^/     - /'
  if [ "$pub" -le 2 ]; then P "small public surface ($pub non-loopback listeners)"
  else W "$pub services listening off-loopback" "bind to 127.0.0.1 where possible; firewall/VPN the rest"; fi
else W "ss not available" "apt install iproute2 to inspect listening ports"; fi

H "6. Logging & audit  (Week 9)"
if have systemctl && systemctl is-active --quiet rsyslog 2>/dev/null; then P "rsyslog is running"
elif pgrep -x rsyslogd >/dev/null 2>&1; then P "rsyslogd is running"
else W "rsyslog not confirmed running" "enable rsyslog (and forward logs off-host)"; fi
if is_wsl || [ -n "$SKIP_AUDITD" ]; then
  S "auditd not evaluated (WSL2 / skipped)" "the WSL2 kernel has no CONFIG_AUDIT — run this domain on a systemd VM (Multipass or VirtualBox). Not counted in the score."
elif dpkg -l auditd 2>/dev/null | grep -q '^ii'; then
  P "auditd is installed"
  if have auditctl && [ "$(auditctl -l 2>/dev/null | grep -c .)" -gt 0 ]; then P "auditd has rules loaded"
  else W "auditd installed but no rules loaded" "add watches: /etc/audit/rules.d/*.rules (see Week 9)"; fi
else F "auditd not installed" "apt install auditd; watch identity files + config dirs"; fi

H "7. Kernel hardening  (sysctl)"
chk(){ v=$(sysctl -n "$1" 2>/dev/null); [ "$v" = "$2" ] && P "$1 = $2" || W "$1 = ${v:-unset} (want $2)" "sysctl -w $1=$2 (persist in /etc/sysctl.d)"; }
chk net.ipv4.conf.all.rp_filter 1
chk kernel.randomize_va_space 2
v=$(sysctl -n net.ipv4.ip_forward 2>/dev/null); [ "$v" = "0" ] && P "net.ipv4.ip_forward = 0 (not a router)" || W "net.ipv4.ip_forward = $v" "set 0 unless this host routes traffic"

H "8. Filesystem  (Weeks 3)"
ww=$(find /etc -xdev -type f -perm -0002 2>/dev/null | wc -l)
[ "$ww" -eq 0 ] && P "no world-writable files under /etc" || F "$ww world-writable file(s) under /etc" "chmod o-w on each (find /etc -perm -0002 -type f)"
suid=$(find /usr/bin /bin -xdev -perm -4000 -type f 2>/dev/null | wc -l)
echo "  SUID binaries in /usr/bin,/bin: $suid  (review the list; fewer is better)"

H "9. Privilege / sudo  (Week 8 analog)"
if grep -rhqs 'NOPASSWD' /etc/sudoers /etc/sudoers.d 2>/dev/null; then
  W "a NOPASSWD sudo rule exists" "require a password for sudo unless strictly needed"
else P "sudo requires a password (no NOPASSWD found)"; fi

H "10. Time sync  (Week 9)"
if have timedatectl && timedatectl show -p NTPSynchronized --value 2>/dev/null | grep -qi yes; then P "clock is NTP-synchronized"
else W "NTP sync not confirmed" "enable systemd-timesyncd / chrony; log in UTC"; fi

total=$((pass+warn+fail))
echo
echo "================ score ================"
printf "  PASS %d   WARN %d   FAIL %d   SKIP %d   (of %d scored checks)\n" "$pass" "$warn" "$fail" "$skip" "$total"
pct=$(( total>0 ? pass*100/total : 0 ))
echo "  hardening score: ${pct}%   —  aim to turn every FAIL into PASS, then the WARNs."
[ "$skip" -gt 0 ] && echo "  SKIP = not applicable on this platform (e.g. auditd on WSL2) — excluded from the score, not a failure."
[ "$fail" -gt 0 ] && echo "  FAILs are the priorities: they are open doors, not style points."
exit 0
