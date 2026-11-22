#!/usr/bin/env bash
# setup.sh — run INSIDE the disposable container (see start-lab.sh).
#
# Unlike the live DNS spoof (which needs the VM lab + an on-path MITM), the SNMP
# leak reproduces perfectly in one container: this installs snmpd with the
# classic 'public' community and the tools to read + sniff it, plus scapy for
# the DNS packet work. Everything is in the --rm container and vanishes on exit.
set -e

echo "== installing dns + snmp tooling =="
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq dnsutils snmp snmpd python3-scapy tcpdump tshark >/dev/null 2>&1 \
  || apt-get install -y -qq dnsutils snmp snmpd python3-scapy tcpdump tshark >/dev/null

echo "== starting snmpd with community 'public' (the insecure default) =="
cat > /etc/snmp/snmpd.conf <<'EOF'
rocommunity public 127.0.0.1
sysLocation Server Room A
sysContact admin@netmind.local
agentAddress udp:127.0.0.1:161
EOF
sed -i 's/^mibs :/# mibs :/' /etc/snmp/snmp.conf 2>/dev/null || true
pkill snmpd 2>/dev/null || true; sleep 1
/usr/sbin/snmpd -Lf /tmp/snmpd.log 2>/dev/null || echo "  (snmpd may already be running)"
sleep 2

echo
echo "Ready. Try the leak + the DNS packets:"
echo "  MIBS=ALL snmpwalk -v2c -c public 127.0.0.1 system      # reads the whole system MIB"
echo "  python3 /lab/demo/craft_dns.py                          # SHOW a DNS query + forged answer"
echo "  python3 /lab/demo/dns_monitor.py /lab/demo/samples/dns-spoof.pcap --resolver 192.168.56.1"
echo
echo "The LIVE DNS spoof (bettercap dns.spoof over an ARP MITM) runs on your VM lab"
echo "against 192.168.56.30 only — see 02-lab.md. LEGAL: your lab only."
echo
echo "  cp -r /lab/demo ~/demo    # scripts + samples, writable"
echo "Type 'exit' when done — the whole container is destroyed."
