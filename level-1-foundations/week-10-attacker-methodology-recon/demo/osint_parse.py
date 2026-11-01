#!/usr/bin/env python3
"""
osint_parse.py — see your own PUBLIC footprint the way an attacker does.

Passive recon = learning about a target WITHOUT sending it a single packet, using
only public sources: job ads, certificate-transparency logs, DNS, leaked documents.
This reads the sample artifacts in samples/ (all fictional, for "netmind.example")
and assembles the recon profile an attacker would build — then lists what the
DEFENDER should do to shrink that footprint.

Nothing here touches the network. Run:  python3 osint_parse.py
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, "samples")

# technology -> why an attacker cares
TECH = {
    "NETCONF": "management-plane protocol — a target port/service",
    "RESTCONF": "HTTP API to the same devices — a target endpoint",
    "Elasticsearch": "often exposed, historically unauthenticated — a prize",
    "Jenkins": "CI server — frequent RCE CVEs, holds credentials",
    "Kubernetes": "API server / dashboard — a big attack surface",
    "Docker": "exposed daemon = host takeover",
    "Ubuntu 22.04": "pin OS version -> match known CVEs",
    "PostgreSQL 14": "pin DB version -> match known CVEs",
    "FastAPI": "the app framework — informs injection/auth testing",
    "Ansible": "config mgmt — holds secrets / lateral movement",
    "Grafana": "dashboards — known auth-bypass CVEs",
    "GitLab": "source + CI — credentials and RCE history",
    "TR-069": "CPE management — the device fleet",
}

INTERESTING_SUB = ("dev", "staging", "test", "jenkins", "grafana", "vpn", "internal", "git")


def read(name):
    with open(os.path.join(S, name)) as f:
        return f.read()


def from_jobpost(text):
    found = [(t, why) for t, why in TECH.items() if t.lower() in text.lower()]
    emails = sorted(set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+", text)))
    return found, emails


def from_crt(text):
    subs = sorted({e["name_value"] for e in json.loads(text)})
    hot = [s for s in subs if any(k in s for k in INTERESTING_SUB)]
    return subs, hot


def from_dns(text):
    mx = re.findall(r"MX\s+\d+\s+(\S+)", text)
    dmarc = re.search(r'p=(\w+)', text)
    spf = "spf1" in text
    vpn = re.findall(r"(vpn\.\S+?)\.\s", text)
    provider = "Microsoft 365 / Outlook" if "outlook.com" in text else ("Google" if "google" in text else "unknown")
    return mx, (dmarc.group(1) if dmarc else None), spf, provider


def line(c):
    print("  " + c)


if __name__ == "__main__":
    tech, emails = from_jobpost(read("job-posting.txt"))
    subs, hot = from_crt(read("crt-sh.json"))
    mx, dmarc, spf, provider = from_dns(read("dns-records.txt"))

    print("=" * 64)
    print("ATTACKER'S RECON PROFILE  —  target: netmind.example  (passive only)")
    print("=" * 64)

    print("\n[tech stack]  from the job posting — each is something to target:")
    for t, why in tech:
        line("%-14s %s" % (t, why))
    print("\n[identities]  email / username format leaked:")
    for e in emails:
        line(e + "   -> username scheme for password-spraying later")

    print("\n[subdomains]  from certificate-transparency logs (%d total):" % len(subs))
    for s in hot:
        line(s + "   <- non-prod / infra: often weaker than production")

    print("\n[email + spoofing]  from DNS:")
    line("mail provider: " + provider + "  (" + (mx[0] if mx else "?") + ")")
    line("SPF present: %s   DMARC policy: p=%s" % (spf, dmarc))
    if dmarc == "none":
        line("DMARC p=none  ->  the domain can be SPOOFED in phishing (no enforcement)")

    print("\n" + "-" * 64)
    print("DEFENSIVE RECOMMENDATIONS  —  shrink this footprint")
    print("-" * 64)
    line("Job ads: describe skills, not exact products/versions (drop 'Ubuntu 22.04', 'PostgreSQL 14').")
    line("Subdomains: dev/staging/jenkins/grafana must NOT be internet-facing — put them behind the VPN.")
    line("CT logs are public and un-hideable: assume every cert name is known; don't rely on 'secret' hostnames.")
    line("DMARC: move p=none -> p=reject (with SPF+DKIM) so your domain can't be spoofed.")
    line("Documents: strip metadata before publishing (see the .docx exercise).")
