#!/usr/bin/env bash
# setup.sh — run INSIDE the disposable container (see start-lab.sh).
#
# Installs the capture + analysis tools and a few target services on
# 127.0.0.1, so you can capture a live scan without the VM lab. Everything
# lives in the --rm container and vanishes on exit.
#
# After this finishes, see 02-lab.md:
#   - analyse the ready-made capture:  tshark -r /lab/demo/samples/traffic.pcap
#   - or capture your own scan live (two shells; commands printed below)
#
# Note: Zeek isn't installed here (it's not in the base repos). Use the
# provided demo/samples/conn.log for the Zeek part, and install Zeek on your
# Kali when convenient (see notes.md).
set -e

echo "== installing capture tools ( tcpdump, tshark, nmap, curl ) =="
export DEBIAN_FRONTEND=noninteractive
echo "wireshark-common wireshark-common/install-setuid boolean true" | debconf-set-selections
apt-get update -qq
apt-get install -y -qq tcpdump tshark nmap curl nginx-light openssh-server python3 >/dev/null

echo "== starting target services on 127.0.0.1 (so there's something to scan) =="
sed -i '/listen \[::\]/d' /etc/nginx/sites-enabled/default 2>/dev/null || true
mkdir -p /var/log/nginx /var/lib/nginx/body /run/sshd
ssh-keygen -A >/dev/null 2>&1 || true
nginx 2>/dev/null || echo "  (nginx may already be running)"
/usr/sbin/sshd 2>/dev/null || echo "  (sshd may already be running)"
python3 -m http.server 8000 >/dev/null 2>&1 &
sleep 2

echo
echo "Ready. Two ways to get a capture:"
echo "  A) use the ready-made one:   tshark -r /lab/demo/samples/traffic.pcap | head"
echo "  B) capture your own scan live (two shells):"
echo "       shell 1:  tcpdump -i lo -w /tmp/cap.pcap        # Ctrl-C to stop"
echo "       shell 2:  nmap -sT -p 1-100 127.0.0.1           # make traffic"
echo "     then:       tshark -r /tmp/cap.pcap -Y 'tcp.flags.syn==1 && tcp.flags.ack==0' | wc -l"
echo
echo "  cp -r /lab/demo ~/demo    # flow_analyze.py + samples (conn.log, traffic.pcap)"
echo "Type 'exit' when done — the whole container is destroyed."
