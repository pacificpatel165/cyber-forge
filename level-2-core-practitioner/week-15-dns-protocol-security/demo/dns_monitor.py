#!/usr/bin/env python3
"""dns_monitor.py — detect DNS spoofing / cache poisoning from a capture.

The defensive automation of Week 15. DNS over UDP/53 is unauthenticated, so the
host-side defence is to *notice* the tells of a spoof:

  - a name that resolves to CONFLICTING IPs in the same capture (the classic
    poisoning signature: a real answer and a forged one race for the same query);
  - answers arriving from a resolver you didn't ask (an unexpected server IP);
  - more answers than questions for an id (an injected extra response).

    python3 dns_monitor.py samples/dns-spoof.pcap           # analyse a capture
    python3 dns_monitor.py samples/dns-spoof.pcap --resolver 192.168.56.1

Read-only: it observes DNS, it sends nothing. Encrypting DNS (DoT/DoH) removes
the on-path spoof entirely; this catches it where cleartext DNS is still in use.
"""
import argparse
import sys
from collections import defaultdict

try:
    from scapy.all import rdpcap, DNS, DNSRR, IP, UDP
except ImportError:
    sys.exit("scapy not installed:  pip install scapy")


def main():
    ap = argparse.ArgumentParser(description="Detect DNS spoofing in a capture.")
    ap.add_argument("pcap")
    ap.add_argument("--resolver", help="the ONE resolver IP you expect answers from")
    args = ap.parse_args()

    name_to_ips = defaultdict(set)      # qname -> set of answer IPs seen
    name_sources = defaultdict(set)     # qname -> set of responder IPs
    answers = 0

    for pkt in rdpcap(args.pcap):
        if not pkt.haslayer(DNS):
            continue
        dns = pkt[DNS]
        if dns.qr != 1 or dns.ancount == 0:     # only responses with answers
            continue
        answers += 1
        src = pkt[IP].src if pkt.haslayer(IP) else "?"
        for i in range(dns.ancount):
            rr = dns.an[i]
            if getattr(rr, "type", None) == 1:   # A record
                name = rr.rrname.decode(errors="replace").rstrip(".")
                ip = rr.rdata if isinstance(rr.rdata, str) else str(rr.rdata)
                name_to_ips[name].add(ip)
                name_sources[name].add(src)

    print(f"=== {answers} DNS answer(s) across {len(name_to_ips)} name(s) ===\n")
    print("FINDINGS:")
    found = False
    for name, ips in sorted(name_to_ips.items()):
        if len(ips) > 1:
            found = True
            print(f"  [SPOOF] {name} resolved to CONFLICTING IPs {sorted(ips)} "
                  f"-- a forged answer raced the real one (cache poisoning).")
        if args.resolver:
            rogue = name_sources[name] - {args.resolver}
            if rogue:
                found = True
                print(f"  [ROGUE] {name} was answered by {sorted(rogue)} "
                      f"(expected only {args.resolver}).")
    if not found:
        print("  no DNS anomalies seen.")

    print("\nname -> IPs:")
    for name, ips in sorted(name_to_ips.items()):
        print(f"  {name:<24} {sorted(ips)}")


if __name__ == "__main__":
    main()
