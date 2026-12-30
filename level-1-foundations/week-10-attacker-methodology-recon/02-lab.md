# Week 10 · Attacker methodology & recon — Lab

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> [!IMPORTANT]
> **Start clean, even if you jumped straight to this week.**
> **You need:** Docker or your own WSL; ports 8000 and 9000 free. Scan only your own machine.
> From the repo folder, list leftovers from any week, then remove them:
> ```bash
> bash tools/lab-reset.sh          # lists only
> bash tools/lab-reset.sh --yes    # removes what was listed
> ```

> You'll do reconnaissance the way an attacker does — **against yourself**. Parts A–B are **passive** (parse public artifacts for a fictional company, see the footprint it leaks); Part C is **active** (scan services on your **own container** with `nmap`); Part D turns it around into detection and surface-reduction. Everything runs locally and legally: sample files, and `127.0.0.1`.

![Passive vs active recon — this lab does passive on samples, active on your own box](img/recon-passive-vs-active.svg)

---

## Contents

- [How to read this lab](#how-to-read-this-lab)
- [Set up the box](#set-up-the-box)
- [Part A — Basic (Tue): passive recon / OSINT on yourself (~20 min)](#part-a--basic-tue-passive-recon--osint-on-yourself-20-min)
- [Part B — Intermediate (Wed): document metadata — the hidden leak (~15 min)](#part-b--intermediate-wed-document-metadata--the-hidden-leak-15-min)
- [Part C — Advanced (Thu): active recon with nmap, on your own box (~30 min)](#part-c--advanced-thu-active-recon-with-nmap-on-your-own-box-30-min)
- [Part D — Detect & fix (Fri): recon → logs → smaller surface (~20 min)](#part-d--detect--fix-fri-recon--logs--smaller-surface-20-min)
- [What "good" looks like this week](#what-good-looks-like-this-week)

---

## How to read this lab

Each step has a **where-it-runs** banner. In this lab there are only two kinds: **passive** (reads sample files — touches no network) and **active** (`nmap` against **`127.0.0.1`** — your own container). Each step has a short *what it does / what you should see / why*.

**Ethics / legal line — read it:** the only active target in this lab is **your own container** (`127.0.0.1`). The passive steps parse **provided sample files** about a fictional company (`netmind.example`). **Never** point `nmap` or any enumeration at a host, domain, or person you don't own or have **written permission** to test. No scope, no scan.

---

## Set up the box

> **Fastest path** — from your WSL repo:
>
> ```bash
> cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-1-foundations/week-10-attacker-methodology-recon
> bash start-lab.sh
> ```
>
> Then inside the container:

```bash
bash /lab/setup.sh                 # nmap, iproute2, python3, unzip, jq
cp -r /lab/demo ~/demo && cd ~/demo
ls samples/                        # job-posting.txt, crt-sh.json, dns-records.txt, leaked-quarterly-report.docx
```

The `demo/` folder holds `osint_parse.py` (builds the recon profile from public artifacts), `surface_map.py` (the defender's inside view of listening ports), and `samples/` with the public footprint of the fictional `netmind.example`.

---

## Part A — Basic (Tue): passive recon / OSINT on yourself (~20 min)

**Passive — touches no network.** You've been handed the public artifacts an attacker would collect about `netmind.example`. Build the profile they'd build — then imagine it's *your* company.

### A1 · the raw threads — read what's public

```bash
# a job posting leaks the exact tech stack:
grep -iE 'NETCONF|RESTCONF|Elasticsearch|Jenkins|Kubernetes|Ubuntu|PostgreSQL|FastAPI' samples/job-posting.txt
# certificate-transparency logs leak subdomains (Week 5) — including non-prod:
jq -r '.[].name_value' samples/crt-sh.json | sort -u
# DNS leaks the mail provider and whether the domain can be spoofed:
grep -E 'MX|DMARC' samples/dns-records.txt
```

**What you should see:** the stack (NETCONF/RESTCONF, Elasticsearch, Jenkins, Kubernetes, Ubuntu 22.04, PostgreSQL 14, FastAPI); subdomains including **`dev.`, `staging.`, `jenkins.`, `grafana.`, `vpn.`**; an Outlook/M365 `MX` and **`DMARC ... p=none`**. **Why it matters:** none of this touched the target — it's all public — yet you now know what software to attack (and its versions → CVEs), which non-prod hosts to probe (often weaker), and that the domain is **spoofable** for phishing.

### A2 · assemble the profile automatically

```bash
python3 ~/demo/osint_parse.py
```

**What you should see** (trimmed):

```
ATTACKER'S RECON PROFILE  —  target: netmind.example  (passive only)

[tech stack]  from the job posting — each is something to target:
  Elasticsearch  often exposed, historically unauthenticated — a prize
  Jenkins        CI server — frequent RCE CVEs, holds credentials
  Ubuntu 22.04   pin OS version -> match known CVEs
  ...
[subdomains]  from certificate-transparency logs (9 total):
  dev.netmind.example   <- non-prod / infra: often weaker than production
  jenkins.netmind.example   <- non-prod / infra: often weaker than production
  ...
[email + spoofing]  from DNS:
  DMARC p=none  ->  the domain can be SPOOFED in phishing (no enforcement)

DEFENSIVE RECOMMENDATIONS  —  shrink this footprint
  ...
```

**Why:** the tool just did what an analyst (or an attacker) does — correlate scattered public facts into one picture, *and* list the fixes. Read `cat ~/demo/osint_parse.py` to see there's no magic: it's pattern-matching public data. The lesson is how **much** is inferable without sending a single packet.

---

## Part B — Intermediate (Wed): document metadata — the hidden leak (~15 min)

**Passive — touches no network.** A published file is more than its visible content. Office documents (`.docx`, `.xlsx`, `.pptx`) are ZIP archives whose XML parts carry **metadata** — authors, software versions, even internal file paths. `samples/leaked-quarterly-report.docx` is a "leaked" internal doc.

### B1 · crack it open

```bash
# a .docx is just a zip — list what's inside:
unzip -l samples/leaked-quarterly-report.docx
# the core metadata: who wrote and last-edited it
unzip -p samples/leaked-quarterly-report.docx docProps/core.xml; echo
# the app metadata: authoring software + company + any template path
unzip -p samples/leaked-quarterly-report.docx docProps/app.xml; echo
```

**What you should see:** `core.xml` reveals `<dc:creator>j.patel</dc:creator>` and `<cp:lastModifiedBy>a.kumar (admin)</cp:lastModifiedBy>`; `app.xml` reveals the `Company`, the authoring app, and a **template path** `C:\Users\j.patel\AppData\...\netmind-internal.dotx`. **Why this is gold to an attacker:** you just learned a real **username scheme** (`j.patel`, `a.kumar`), that one editor is an **admin**, the **company name**, and an **internal Windows path with a username in it** — all from a file someone published, no network touched. (The real-world tool for this across many file types is `exiftool`; the ZIP trick works for Office files anywhere.)

### B2 · the defensive takeaway

```bash
echo "Fix: strip metadata before publishing — e.g. 'Inspect Document' in Office,"
echo "     exiftool -all= file, or a server-side scrub in the publishing pipeline."
```

**Why:** usernames gathered here feed **password-spraying** and **phishing** later in the kill chain. Metadata stripping is a cheap control that closes a whole recon avenue.

---

## Part C — Advanced (Thu): active recon with nmap, on your own box (~30 min)

**Active — target is `127.0.0.1`, YOUR container.** Now you send packets — legally, because the only target is your own box. You'll stand up a couple of "services," scan them, and watch how much a scan reveals.

### C1 · start some targets, then scan for open ports

```bash
python3 -m http.server 8000 >/dev/null 2>&1 &          # a web service on your own box
python3 -m http.server 9000 >/dev/null 2>&1 &          # another
nmap -sT -p 1-10000 --open 127.0.0.1                    # TCP-connect scan (no root needed)
```

**What you should see:** `nmap` reports `8000/tcp open` and `9000/tcp open` (plus anything else you've started). **Why:** `-sT` completes a normal TCP handshake to each port — the most basic active technique — and `--open` shows only what's listening. This is the attacker's first active move: *what can I even reach?* (MITRE **T1595**, Active Scanning.)

### C2 · version detection — the real prize

```bash
nmap -sV -p 8000,9000 127.0.0.1
```

**What you should see:**

```
PORT     STATE SERVICE VERSION
8000/tcp open  http    SimpleHTTPServer 0.6 (Python 3.10.x)
9000/tcp open  http    SimpleHTTPServer 0.6 (Python 3.10.x)
```

**Why this matters most:** `-sV` grabbed the service **banner** and identified the exact software **and version** — Python's dev HTTP server even announces its Python version. That version string maps straight to known **CVEs**: fingerprint → vulnerability → exploit. The lesson for the defender: **services that announce their version hand the attacker a shopping list** — suppress banners, and patch so the version has no open CVE.

### C3 · the defender's inside view

```bash
python3 ~/demo/surface_map.py
```

**What you should see:** a table of every listening TCP socket with the process behind it, flagging any bound to a non-loopback address as **reachable off-host**, and labelling risky ports. **Why:** `nmap` is the *outside* view (what an attacker reaches); `surface_map.py` is the *inside* view (what's actually running and on which interface). The **gap** between them — services listening on `0.0.0.0` that shouldn't be reachable — is your real attack surface. Closing that gap (bind to `127.0.0.1`, firewall, VPN) is the fix.

---

## Part D — Detect & fix (Fri): recon → logs → smaller surface (~20 min)

**Defender synthesis.** Recon is the attacker's first move — so it's your first chance to react. Two jobs: **detect** the active probes, and **shrink** what recon finds.

### D1 · map each recon move to a detection (ties to Week 9)

| Attacker move | In your logs | Detection | ATT&CK |
|---|---|---|---|
| port scan (your Part C) | one IP → many ports in seconds; refused-connection bursts | "N ports from 1 IP / minute" | T1046 / T1595 |
| web/dir enumeration | 404/401/403 burst from one IP; scanner User-Agent | "404 spike / scanner UA" | T1595.003 |
| login probing | repeated `Failed password` / invalid user (Week-9 `auth.log`) | `log_analyze.py` brute-force rule | T1110 / T1589 |

**Why:** passive recon is invisible, but each **active** move above is a loggable event — and these are the **earliest** warnings in the kill chain, before any exploit. You already built the brute-force detector in Week 9; port-scan and enumeration detections are the same pattern over firewall/web logs.

### D2 · write the surface-reduction finding

Pull Parts A–C together into one defender's report on `netmind.example`'s footprint.

**Model finding:**
> **Excessive public attack surface from recon exposure (Severity: High).** Passive OSINT alone (job posting, certificate-transparency logs, DNS, a published `.docx`) reveals: the **exact technology stack with versions** (Ubuntu 22.04, PostgreSQL 14, Jenkins, Elasticsearch — directly mappable to CVEs); **non-production and infra subdomains** (`dev.`, `staging.`, `jenkins.`, `grafana.`) that should not be internet-facing; a **spoofable domain** (`DMARC p=none`); and **valid internal usernames** plus an admin identity and internal path from document metadata. Active scanning of exposed services additionally leaks **software versions** via banners. **Impact:** an attacker builds a complete target profile — what to exploit, where it's weakest, whom to phish/spray — without authorization and largely undetectably. **Fix:** generic job ads (skills, not products/versions); move non-prod/infra behind the VPN; set **DMARC `p=reject`** with SPF+DKIM; strip document metadata in the publishing pipeline; suppress service version banners and patch to close CVEs; and add **port-scan / enumeration detections** on the log stream (Week 9). **Verify:** re-run `osint_parse.py`-style checks and confirm versions/subdomains/usernames no longer leak; `nmap -sV` no longer returns version strings; a test scan raises an alert.

---

## What "good" looks like this week

- You built an attacker's **recon profile** from public artifacts alone — and can name what each source (job ad, CT log, DNS, document) leaked.
- You extracted **usernames and software from a document's metadata** with nothing but `unzip`.
- You ran `nmap` against **your own container**, found open ports, and saw `-sV` announce exact **versions** — and can explain why that's the attacker's prize.
- You compared the **outside view** (nmap) with the **inside view** (`surface_map.py`) and can define *attack surface* as the reachable gap.
- You mapped each **active** recon move to a **log signature + detection** (Week 9) and wrote the surface-reduction finding.
- You can state the **ethics rule** in one line: only scan what you own or are permitted, in writing, to test.
