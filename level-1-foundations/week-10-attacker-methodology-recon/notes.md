# Week 10 · Attacker methodology & recon — my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### Passive vs active recon (one line each + which is detectable)
- passive —
- active —


### The Cyber Kill Chain (7 stages, from memory)
1. 2. 3. 4. 5. 6. 7.


### What my own footprint leaks (from the OSINT exercise)
- tech stack —
- subdomains —
- usernames —
- spoofable? —


### How active recon shows up in my logs (and the detection)


### The ethics rule, in one line


### What broke / gotchas (mine)


### Follow-ups / questions for next week (Level 1 capstone)


---

# Glossary — abbreviations & keywords

Quick lookup for every term this week throws at you.

| Term | Meaning |
|---|---|
| **Recon** | reconnaissance — gathering info about a target before attacking |
| **OSINT** | Open-Source Intelligence — intel from public sources (no touching the target) |
| **Passive recon** | learn without sending a packet to the target (stealthy, mostly legal on public data) |
| **Active recon** | send packets at the target (scanning, enumeration) — noisy, needs authorization |
| **Footprinting** | building the full profile of a target's internet presence |
| **Attack surface** | every point where a target can be reached or attacked |
| **Enumeration** | actively listing services, users, shares, directories |
| **Fingerprinting** | identifying exact software / OS and **version** |
| **Banner grabbing** | reading a service's identifying text (name + version) |
| **Cyber Kill Chain** | Lockheed Martin's 7-stage intrusion model (Recon → ... → Actions) |
| **MITRE ATT&CK** | catalogue of real attacker behaviours (tactics + techniques) |
| **tactic / technique** | the attacker's goal (e.g. TA0043 Recon) / a specific way to do it (e.g. T1595) |
| **TTP** | Tactics, Techniques & Procedures |
| **C2** | Command and Control — the attacker's remote-control channel |
| **CVE** | a catalogued vulnerability; a pinned software version maps to its CVEs |
| **CT** | Certificate Transparency — public cert logs that leak subdomains (crt.sh) |
| **Shodan / Censys** | services that scan the whole internet; querying them is passive *for you* |
| **DNS / WHOIS / RDAP** | public name records / domain registration data |
| **SPF / DKIM / DMARC** | email-auth records; **DMARC p=none** = domain is spoofable |
| **DMARC p=reject** | enforce — forged mail from your domain is dropped |
| **ASM / EASM** | Attack Surface Management — continuous self-recon as a defensive control |
| **RoE** | Rules of Engagement — the written scope/permission for an authorized test |
| **nmap** | the port scanner (`-sT` connect, `-sS` SYN, `-sV` version, `-T0..5` timing) |
| **honeytoken / honeypot** | a decoy with no legit use; any interaction = a high-confidence alert |

# Reference

## 1. Setup (container)

```bash
bash start-lab.sh
bash /lab/setup.sh                 # nmap, iproute2, python3, unzip, jq
cp -r /lab/demo ~/demo && cd ~/demo
```

## 2. Passive recon (parse the sample public footprint)

```bash
grep -iE 'NETCONF|Elasticsearch|Jenkins|Ubuntu|PostgreSQL|FastAPI' samples/job-posting.txt  # tech stack
jq -r '.[].name_value' samples/crt-sh.json | sort -u                                         # subdomains (CT)
grep -E 'MX|DMARC' samples/dns-records.txt                                                   # mail + spoofability
python3 ~/demo/osint_parse.py                                                                # full profile + fixes
```

## 3. Document metadata (a .docx is a zip)

```bash
unzip -l samples/leaked-quarterly-report.docx                       # what's inside
unzip -p samples/leaked-quarterly-report.docx docProps/core.xml     # creator, lastModifiedBy
unzip -p samples/leaked-quarterly-report.docx docProps/app.xml      # company, app, template path
# real-world, any file type:  exiftool <file>   ·   strip with:  exiftool -all= <file>
```

## 4. Active recon — ONLY on 127.0.0.1 (your own box)

```bash
python3 -m http.server 8000 >/dev/null 2>&1 &     # a target you own
nmap -sT -p 1-10000 --open 127.0.0.1              # open ports (no root)
nmap -sV -p 8000 127.0.0.1                        # service + VERSION (the CVE prize)
python3 ~/demo/surface_map.py                     # defender's inside view of listening ports
```

## 5. Recon -> detection (ties to Week 9)

| move | log signature | detection | ATT&CK |
|---|---|---|---|
| port scan | 1 IP -> many ports in seconds | N ports / IP / minute | T1046 / T1595 |
| web enumeration | 404/401/403 burst + scanner UA | 404 spike / scanner UA | T1595.003 |
| login probing | repeated Failed password / invalid user | brute-force rule (Wk9) | T1110 / T1589 |

## 6. Gotchas

| Symptom | Cause | Fix |
|---|---|---|
| `nmap -sS` needs root / fails | SYN scan uses raw sockets | use `-sT` (connect scan) unprivileged, or run as root |
| scan "finds nothing" | nothing is listening yet | start a target first (`python3 -m http.server 8000 &`) |
| `surface_map.py` says no `ss` | iproute2 not installed | `apt-get install -y iproute2` (setup.sh does this) |
| a low-and-slow scan evades the alert | threshold rules miss `-T0/-T1` | add deception/honeytokens + behavioural baselining |

## 7. Tie-in + where this goes

- **NETCONF/NMS:** the management plane is a prime recon target (CT for hostnames, job ads for stack, scanning for ports/versions). Defence = ASM on your own perimeter, management ports off the internet, suppress banners, DMARC reject, feed scan/enum detections to Elastic.
- **Ethics:** only scan what you own or are permitted (RoE) to test. No scope, no scan.
- **Next (Level 1 capstone):** harden one Linux host end to end and write it up — pulling together Weeks 1-10 into your first portfolio repo.
- **Level 2:** these techniques hands-on against targets you own — Nmap deep dive, enumeration, then the vulnerabilities they uncover.
