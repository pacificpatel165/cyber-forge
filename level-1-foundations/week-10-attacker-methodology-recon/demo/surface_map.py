#!/usr/bin/env python3
"""
surface_map.py — your attack surface from the INSIDE (the defender's view).

An attacker scans you from the outside (Part B, nmap). As the defender you have a
better vantage: you can ask the host itself "what are you listening on, and which
process owns each port?" This lists every listening TCP socket and flags the ones
that would be risky to expose — the gap between "what's running" and "what should
be reachable" is your attack surface.

Reads `ss -ltnp` (iproute2). Run:  python3 surface_map.py
"""
import re, shutil, subprocess

# port -> (service, note)
KNOWN = {
    22:   ("ssh",         "admin access — keep behind VPN / key-only"),
    80:   ("http",        "plaintext — redirect to 443"),
    443:  ("https",       "ok if intended to be public"),
    2379: ("etcd",        "NEVER expose — cluster secrets"),
    3306: ("mysql",       "DB — bind to localhost / private net only"),
    5432: ("postgres",    "DB — bind to localhost / private net only"),
    6379: ("redis",       "often unauthenticated — do not expose"),
    8080: ("http-alt",    "app/proxy — check auth before exposing"),
    8000: ("http-dev",    "dev server — never on a public interface"),
    9000: ("app",         "app port — confirm it should be reachable"),
    9200: ("elasticsearch","historically unauthenticated — do not expose"),
    830:  ("netconf",     "device mgmt — restrict to the NMS network"),
}


def listening():
    if not shutil.which("ss"):
        return None
    out = subprocess.run(["ss", "-ltnp"], capture_output=True, text=True).stdout
    rows = []
    for ln in out.splitlines()[1:]:
        m = re.search(r"\s(\S+):(\d+)\s+\S+\s+(.*)$", ln)
        if not m:
            continue
        addr, port, proc = m.group(1), int(m.group(2)), m.group(3)
        pname = re.search(r'\("([^"]+)"', proc)
        rows.append((addr, port, pname.group(1) if pname else "?"))
    return rows


if __name__ == "__main__":
    rows = listening()
    print("ATTACK SURFACE (listening TCP sockets) — the inside view\n")
    if rows is None:
        print("  'ss' not found — run:  apt-get install -y iproute2")
    elif not rows:
        print("  nothing is listening. A fresh container's surface is near-zero —")
        print("  start a service (e.g. python3 -m http.server 8000) and re-run.")
    else:
        print("  %-18s %-6s %-12s %s" % ("bind address", "port", "process", "note"))
        for addr, port, pname in sorted(rows, key=lambda r: r[1]):
            svc, note = KNOWN.get(port, ("?", "unknown service — identify it"))
            public = "" if addr in ("127.0.0.1", "::1") else "  <- NOT loopback: reachable off-host!"
            print("  %-18s %-6d %-12s %s%s" % (addr, port, pname, note, public))
        print("\n  Rule: a port only reduces to risk if it's REACHABLE. Bind to 127.0.0.1,")
        print("  firewall the rest, and put admin/infra ports behind the VPN.")
