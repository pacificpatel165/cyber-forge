#!/usr/bin/env python3
"""craft_dns.py — SHOW how a DNS query and a FORGED DNS answer are built.

Educational illustrator for Week 15. DNS over UDP/53 has no authentication, so
an on-path attacker (e.g. after the Week-14 ARP MITM) can answer a victim's
query with a lie. This constructs and *prints* the packets so you can see the
fields that get forged — it sends nothing. The live spoof in the lab is done
with the standard tools (ettercap/bettercap dns.spoof, dnsspoof) on your own
host-only VMs only.

    python3 craft_dns.py                 # print the query + the forged answer
    python3 craft_dns.py --pcap out.pcap # also save a legit+forged pair for dns_monitor.py

LEGAL: build/inspect freely; only ever *send* spoofed DNS on a lab you own.
"""
import argparse
from scapy.all import IP, UDP, DNS, DNSQR, DNSRR, wrpcap


def dns_query(qname="bank.example.com", client="192.168.56.30", resolver="192.168.56.1"):
    """What the victim sends: 'what is the A record for bank.example.com?'"""
    return (IP(src=client, dst=resolver)
            / UDP(sport=50000, dport=53)
            / DNS(id=0x1337, rd=1, qd=DNSQR(qname=qname, qtype="A")))


def forged_answer(qname="bank.example.com", attacker_ip="192.168.56.10",
                  client="192.168.56.30", resolver="192.168.56.1", txid=0x1337):
    """The attacker's lie: 'bank.example.com is at MY ip' — note it must echo the
    query's transaction id (txid) and the question to be accepted."""
    return (IP(src=resolver, dst=client)                       # spoofed: looks like the resolver
            / UDP(sport=53, dport=50000)
            / DNS(id=txid, qr=1, aa=1, rd=1, ra=1,
                  qd=DNSQR(qname=qname, qtype="A"),
                  an=DNSRR(rrname=qname, type="A", ttl=300, rdata=attacker_ip)))


def legit_answer(qname="bank.example.com", real_ip="93.184.216.34",
                 client="192.168.56.30", resolver="192.168.56.1", txid=0x1337):
    return (IP(src=resolver, dst=client)
            / UDP(sport=53, dport=50000)
            / DNS(id=txid, qr=1, aa=0, rd=1, ra=1,
                  qd=DNSQR(qname=qname, qtype="A"),
                  an=DNSRR(rrname=qname, type="A", ttl=3600, rdata=real_ip)))


def main():
    ap = argparse.ArgumentParser(description="Show a DNS query + a forged answer.")
    ap.add_argument("--pcap", help="save a legit+forged answer pair (for dns_monitor.py)")
    args = ap.parse_args()

    q = dns_query()
    forged = forged_answer()

    print("=" * 68)
    print("DNS QUERY  (victim -> resolver, UDP/53, CLEARTEXT)")
    print("=" * 68)
    q.show()
    print("\n" + "=" * 68)
    print("FORGED DNS ANSWER  (attacker's lie: bank.example.com -> attacker IP)")
    print("  must echo the query's id (0x1337) + question to be believed")
    print("=" * 68)
    forged.show()

    if args.pcap:
        wrpcap(args.pcap, [q, legit_answer(), forged])
        print(f"\nsaved query + legit answer + forged answer to {args.pcap}")


if __name__ == "__main__":
    main()
