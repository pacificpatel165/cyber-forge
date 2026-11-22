#!/usr/bin/env bash
# setup.sh — run INSIDE the disposable container (see start-lab.sh).
#
# Layer-2 attacks need MULTIPLE hosts on one real wire, so the live ARP-spoof /
# DHCP exercises run on your VM lab (Kali + .20 + .30), NOT here. This container
# is a tools + packet-inspection sandbox: craft the attack packets to SEE their
# fields, and run the detector against the provided capture.
set -e

echo "== installing scapy + L2 tooling ( python3-scapy, dsniff, tcpdump ) =="
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq python3 python3-scapy dsniff tcpdump >/dev/null \
  || { apt-get install -y -qq python3 python3-pip dsniff tcpdump >/dev/null; pip3 install scapy --break-system-packages -q; }

echo
echo "Ready. In this sandbox you can:"
echo "  1) SEE the attack packets (crafts + prints, sends nothing):"
echo "       python3 /lab/demo/craft_arp.py"
echo "  2) DETECT a spoof in the provided capture:"
echo "       python3 /lab/demo/arp_monitor.py /lab/demo/samples/arp-spoof.pcap"
echo
echo "The LIVE man-in-the-middle (arpspoof/bettercap) + DHCP starvation run on your"
echo "VM lab against 192.168.56.20 / .30 only — see 02-lab.md. LEGAL: your lab only."
echo
echo "  cp -r /lab/demo ~/demo    # scripts + sample pcap, writable"
echo "Type 'exit' when done — the whole container is destroyed."
