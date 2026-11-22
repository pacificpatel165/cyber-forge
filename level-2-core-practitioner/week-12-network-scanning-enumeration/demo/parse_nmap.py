#!/usr/bin/env python3
"""parse_nmap.py — turn an Nmap XML report into a clean inventory + findings.

The automation spine of Week 12: you scan once with `-oX`/`-oA`, then let code
read the result instead of eyeballing it. Nmap's XML is stable and machine-
readable, so a parser like this scales from one host to a whole subnet.

Usage:
    nmap -sV -oX scan.xml 192.168.56.20
    python3 parse_nmap.py scan.xml
    python3 parse_nmap.py scan.xml --csv inventory.csv

It prints, per host, every OPEN port with service + version, then a short
FINDINGS list (version banners that leak info, web services worth enumerating).
Read-only: it parses a file, it never touches the network.
"""
import argparse
import csv
import sys
import xml.etree.ElementTree as ET

# services whose version banner is worth flagging as an information leak
NOISY_BANNER = ("OpenSSH", "nginx", "Apache", "vsftpd", "ProFTPD", "MySQL",
                "Exim", "Postfix", "Samba", "SimpleHTTPServer")
WEB_SERVICES = ("http", "http-alt", "https", "http-proxy")


def parse(path):
    """Return a list of hosts: {ip, hostname, ports:[{port,proto,service,product,version,cpe}]}"""
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, FileNotFoundError) as e:
        sys.exit(f"cannot read nmap XML '{path}': {e}")
    hosts = []
    for h in root.findall("host"):
        if (h.find("status") is not None
                and h.find("status").get("state") != "up"):
            continue
        addr = ""
        for a in h.findall("address"):
            if a.get("addrtype", "").startswith("ipv"):
                addr = a.get("addr", "")
        hn = h.find("hostnames/hostname")
        hostname = hn.get("name") if hn is not None else ""
        ports = []
        for p in h.findall("ports/port"):
            st = p.find("state")
            if st is None or st.get("state") != "open":
                continue
            svc = p.find("service")
            product = (svc.get("product", "") if svc is not None else "")
            version = (svc.get("version", "") if svc is not None else "")
            cpe_el = p.find("service/cpe")
            ports.append({
                "port": int(p.get("portid")),
                "proto": p.get("protocol", "tcp"),
                "service": (svc.get("name", "") if svc is not None else ""),
                "product": product,
                "version": version,
                "cpe": (cpe_el.text if cpe_el is not None else ""),
            })
        ports.sort(key=lambda x: x["port"])
        hosts.append({"ip": addr, "hostname": hostname, "ports": ports})
    return hosts


def banner(p):
    return " ".join(x for x in (p["product"], p["version"]) if x)


def print_report(hosts):
    for host in hosts:
        label = host["ip"] + (f"  ({host['hostname']})" if host["hostname"] else "")
        print(f"\n=== {label} — {len(host['ports'])} open port(s) ===")
        print(f"  {'PORT':>9}  {'SERVICE':<12} VERSION")
        for p in host["ports"]:
            print(f"  {str(p['port'])+'/'+p['proto']:>9}  {p['service']:<12} {banner(p) or '-'}")

        findings = []
        for p in host["ports"]:
            b = banner(p)
            if any(b.startswith(n) for n in NOISY_BANNER):
                findings.append(f"port {p['port']}: exact version exposed -> '{b}' "
                                f"(map to CVEs; hide/patch)")
            if p["service"] in WEB_SERVICES:
                findings.append(f"port {p['port']}: web service -> follow up with "
                                f"http-enum / http-title / a browser")
        if findings:
            print("  FINDINGS:")
            for f in findings:
                print(f"    - {f}")


def write_csv(hosts, path):
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["ip", "hostname", "port", "proto", "service", "product", "version", "cpe"])
        for host in hosts:
            for p in host["ports"]:
                w.writerow([host["ip"], host["hostname"], p["port"], p["proto"],
                            p["service"], p["product"], p["version"], p["cpe"]])
    print(f"\nwrote {path}")


def main():
    ap = argparse.ArgumentParser(description="Summarise an Nmap XML report.")
    ap.add_argument("xml", nargs="?", default="scan.xml", help="nmap -oX output file")
    ap.add_argument("--csv", help="also write a flat CSV inventory")
    args = ap.parse_args()

    hosts = parse(args.xml)
    if not hosts:
        print("no hosts up in this report.")
        return
    print_report(hosts)
    total = sum(len(h["ports"]) for h in hosts)
    print(f"\nsummary: {len(hosts)} host(s) up, {total} open port(s) total.")
    if args.csv:
        write_csv(hosts, args.csv)


if __name__ == "__main__":
    main()
