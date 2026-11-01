# Week 10 · Attacker methodology & recon — Practice

> One sitting, ~30 min. A from-memory drill — passive recon on the samples, then active recon on your own box. Predict what each step reveals **before** you run it. **Only** `127.0.0.1` and the sample files; nothing else.

## Core drill — from memory, in the container (~25 min)

Start the box, `bash /lab/setup.sh`, `cp -r /lab/demo ~/demo && cd ~/demo`. Now, **without looking at the lab file**:

1. **Passive — public artifacts.** From `samples/`, name the **tech stack** (with versions), the **non-prod subdomains**, and whether the domain is **spoofable** (and why).
2. **Passive — document metadata.** From `samples/leaked-quarterly-report.docx`, extract the **creator**, the **last editor**, and the **company**. Say what an attacker does with each.
3. **Active — port scan.** Start a service on your own box, run `nmap -sT` then `-sV`. Name the open port and the **version string**, and why the version matters.
4. **Inside view.** Run `surface_map.py`. Identify any port bound to `0.0.0.0` and give the fix.
5. **Detect.** Map **port scan**, **web enumeration**, and **login probing** each to its **log signature** and **ATT&CK ID**.
6. **Ethics.** State in one line what is legal in this lab and what is not.

> **Done when:** you built a recon profile from public data, leaked usernames from a document, scanned your own box and read a version banner, and mapped each active move to a detection.

<details><summary>Show model answers</summary>

### 1 · passive — public artifacts

```bash
grep -iE 'NETCONF|Elasticsearch|Jenkins|Kubernetes|Ubuntu|PostgreSQL|FastAPI' samples/job-posting.txt
jq -r '.[].name_value' samples/crt-sh.json | grep -E 'dev|staging|jenkins|grafana|vpn'
grep DMARC samples/dns-records.txt
# or all at once:
python3 ~/demo/osint_parse.py
```
**Stack:** NETCONF/RESTCONF, Elasticsearch, Jenkins, Kubernetes, **Ubuntu 22.04**, **PostgreSQL 14**, FastAPI. **Non-prod subdomains:** `dev.`, `staging.`, `jenkins.`, `grafana.`, `vpn.`. **Spoofable? Yes** — `DMARC p=none` means no enforcement, so mail from the domain can be forged. All learned without touching the target.

### 2 · passive — document metadata

```bash
unzip -p samples/leaked-quarterly-report.docx docProps/core.xml; echo
unzip -p samples/leaked-quarterly-report.docx docProps/app.xml; echo
```
**creator** `j.patel`, **lastModifiedBy** `a.kumar (admin)`, **Company** `NetMind Networks`, plus an internal template path under `C:\Users\j.patel\...`. An attacker uses the **username scheme** (`first.last`) for password-spraying, targets the **admin** identity, and uses the company/path detail to make **phishing** more convincing.

### 3 · active — port scan (your own box)

```bash
python3 -m http.server 8000 >/dev/null 2>&1 &
nmap -sT -p 1-10000 --open 127.0.0.1      # open ports
nmap -sV -p 8000 127.0.0.1                # + version
```
`8000/tcp open http` → `-sV` reports **`SimpleHTTPServer 0.6 (Python 3.x)`**. The **version matters** because it maps to known CVEs — fingerprint → vulnerability → exploit. The defender's lesson: suppress version banners and patch.

### 4 · inside view

```bash
python3 ~/demo/surface_map.py
```
Any socket bound to **`0.0.0.0`** (not `127.0.0.1`) is **reachable off-host** — the gap between "running" and "should be reachable." **Fix:** bind it to `127.0.0.1` / a private interface, firewall it, and put admin/infra ports behind the VPN.

### 5 · detect (ties to Week 9)

| move | log signature | ATT&CK |
|---|---|---|
| port scan | one IP → many ports in seconds (conn/firewall logs) | T1046 / T1595 |
| web enumeration | 404/401/403 burst + scanner User-Agent (web logs) | T1595.003 |
| login probing | repeated `Failed password` / invalid user (auth.log) | T1110 / T1589 |

Passive recon is invisible; these **active** moves are your earliest detectable warning in the kill chain.

### 6 · ethics

**Legal here:** parsing the provided sample files, and scanning **`127.0.0.1`** (your own container). **Not legal:** pointing `nmap`/enumeration at any host, domain, or person you don't own or have **written permission** to test. The rule: **no scope, no scan.**

</details>

## Optional reading (later, not required)

- **MITRE ATT&CK** — browse the **Reconnaissance (TA0043)** tactic and its techniques (T1595, T1592, T1596).
- **Lockheed Martin Cyber Kill Chain** — the original white paper.
- `man nmap` — scan types (`-sT`/`-sS`/`-sV`), timing templates, `--script`; and **crt.sh** for CT-log search.
- **Shodan** / **Censys** — internet-wide scan databases (passive *for you* — someone else did the scanning).

**Rules of engagement:** this lab touches only your own container and the sample files. Never run active recon against a system you don't own or have written authorization to test — intent does not make it legal.
