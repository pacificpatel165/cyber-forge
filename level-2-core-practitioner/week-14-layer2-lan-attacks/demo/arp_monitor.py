#!/usr/bin/env python3
"""arp_monitor.py — detect ARP spoofing from a capture (or live).

The defensive automation of Week 14. ARP has no authentication, so the only
defence at the host is to *notice* when it's being lied to. This builds an
IP -> MAC table from the ARP replies it sees and raises an alert the moment one
IP starts claiming a second MAC (the signature of a poisoning attack), plus
flags a flood of unsolicited replies.

    python3 arp_monitor.py samples/arp-spoof.pcap     # analyse a capture
    sudo python3 arp_monitor.py --iface eth1          # watch the lab wire live

Read-only: it observes ARP, it never sends any. This is the host-side version
of what a switch does with Dynamic ARP Inspection (DAI).
"""
import argparse
import sys
from collections import defaultdict

try:
    from scapy.all import ARP, sniff, rdpcap
except ImportError:
    sys.exit("scapy not installed:  pip install scapy")


class Monitor:
    def __init__(self):
        self.ip_to_mac = {}                 # first MAC we trust for each IP
        self.replies = defaultdict(int)     # count of is-at replies per sender IP
        self.alerts = 0

    def handle(self, pkt):
        if not pkt.haslayer(ARP):
            return
        arp = pkt[ARP]
        if arp.op != 2:                     # only 'is-at' replies bind IP->MAC
            return
        ip, mac = arp.psrc, arp.hwsrc.lower()
        self.replies[ip] += 1
        known = self.ip_to_mac.get(ip)
        if known is None:
            self.ip_to_mac[ip] = mac
            print(f"  learn   {ip:<15} is-at {mac}")
        elif known != mac:
            self.alerts += 1
            print(f"  ALERT   {ip:<15} now claims {mac}  "
                  f"(was {known}) -- ARP SPOOFING")

    def summary(self):
        print("\n=== summary ===")
        print(f"  bindings learned : {len(self.ip_to_mac)}")
        print(f"  spoof alerts     : {self.alerts}")
        flood = [(ip, n) for ip, n in self.replies.items() if n >= 10]
        for ip, n in sorted(flood, key=lambda kv: -kv[1]):
            print(f"  FLOOD   {ip} sent {n} is-at replies "
                  f"(gratuitous-ARP flood -- typical of an active poisoner)")
        if self.alerts == 0 and not flood:
            print("  no ARP anomalies seen.")


def main():
    ap = argparse.ArgumentParser(description="Detect ARP spoofing.")
    ap.add_argument("pcap", nargs="?", help="pcap to analyse")
    ap.add_argument("--iface", help="sniff this interface live (needs root)")
    args = ap.parse_args()

    mon = Monitor()
    if args.iface:
        print(f"watching {args.iface} for ARP spoofing (Ctrl-C to stop)...")
        sniff(iface=args.iface, filter="arp", prn=mon.handle, store=False)
    elif args.pcap:
        for pkt in rdpcap(args.pcap):
            mon.handle(pkt)
    else:
        ap.error("give a pcap file or --iface")
    mon.summary()


if __name__ == "__main__":
    main()
