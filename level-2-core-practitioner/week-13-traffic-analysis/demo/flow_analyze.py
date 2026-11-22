#!/usr/bin/env python3
"""flow_analyze.py — read a Zeek conn.log and flag suspicious flows.

The automation spine of Week 13: Wireshark reads one packet; Zeek summarises
every connection into conn.log; this reads that log the way a detection would.
It parses the Zeek TSV header (the `#fields` line, exactly like `zeek-cut`),
then reports:

  - a SCAN signature: one source opening many connections that got no service
    and no/little data back (conn_state S0 / REJ) across many ports;
  - CLEARTEXT services (ftp, telnet, http, pop3, imap, smtp) — creds/data on
    the wire in the clear;
  - a normal-flow summary.

Usage:
    zeek -r traffic.pcap          # produces conn.log (on your Kali)
    python3 flow_analyze.py conn.log

Read-only: it parses a log file, it never touches the network.
"""
import argparse
import sys
from collections import defaultdict

CLEARTEXT = {"ftp", "telnet", "http", "pop3", "imap", "smtp", "snmp"}
SCAN_STATES = {"S0", "REJ", "RSTOS0", "RSTRH", "SH", "SHR"}  # no real data exchange
SCAN_THRESHOLD = 10        # distinct dst ports from one src before we call it a scan


def read_conn_log(path):
    """Yield dict rows from a Zeek conn.log, keyed by the #fields names."""
    fields = None
    try:
        fh = open(path)
    except FileNotFoundError:
        sys.exit(f"cannot open '{path}'")
    with fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith("#fields"):
                fields = line.split("\t")[1:]
                continue
            if line.startswith("#") or not line.strip():
                continue
            if fields is None:
                sys.exit("no #fields header found — is this a Zeek conn.log?")
            parts = line.split("\t")
            yield dict(zip(fields, parts))


def main():
    ap = argparse.ArgumentParser(description="Flag suspicious flows in a Zeek conn.log.")
    ap.add_argument("conn_log", nargs="?", default="conn.log")
    ap.add_argument("--scan-threshold", type=int, default=SCAN_THRESHOLD,
                    help="distinct dst ports from one source to call it a scan")
    args = ap.parse_args()

    rows = list(read_conn_log(args.conn_log))
    if not rows:
        print("no connection records found.")
        return

    # per-source scan evidence: distinct dst ports with a 'no-service' state
    scan_ports = defaultdict(set)
    cleartext = defaultdict(set)     # service -> set(resp_host:port)
    established = 0
    for r in rows:
        src = r.get("id.orig_h", "?")
        state = r.get("conn_state", "")
        svc = r.get("service", "-")
        dport = r.get("id.resp_p", "?")
        if state in SCAN_STATES:
            scan_ports[src].add(dport)
        if state == "SF":
            established += 1
        if svc in CLEARTEXT:
            cleartext[svc].add(f"{r.get('id.resp_h','?')}:{dport}")

    print(f"=== {len(rows)} connections, {established} fully established (SF) ===\n")

    print("FINDINGS:")
    found = False
    for src, ports in sorted(scan_ports.items(), key=lambda kv: -len(kv[1])):
        if len(ports) >= args.scan_threshold:
            found = True
            print(f"  [SCAN] {src} opened no-service connections to "
                  f"{len(ports)} distinct ports (S0/REJ) — classic port-scan fan-out.")
    for svc, dests in sorted(cleartext.items()):
        found = True
        shown = ", ".join(sorted(dests)[:4])
        print(f"  [CLEARTEXT] {svc} seen to {shown} — credentials/data travel "
              f"unencrypted; prefer the TLS/SSH variant.")
    if not found:
        print("  (nothing flagged at current thresholds)")

    # a small normal-vs-suspicious tally
    print("\nby service:")
    tally = defaultdict(int)
    for r in rows:
        tally[r.get("service", "-")] += 1
    for svc, n in sorted(tally.items(), key=lambda kv: -kv[1]):
        label = "cleartext" if svc in CLEARTEXT else ""
        print(f"  {svc:<8} {n:>3}  {label}")


if __name__ == "__main__":
    main()
