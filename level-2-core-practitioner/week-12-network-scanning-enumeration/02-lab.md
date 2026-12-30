# Week 12 · Network scanning & enumeration — Lab

> [!IMPORTANT]
> **Start clean, even if you jumped straight to this week.**
> **You need:** The Level 2 VM lab (LEVEL-2-LAB-SETUP.md): Kali and at least one target, restored to the clean snapshot.
> From the repo folder, list leftovers from any week, then remove them:
> ```bash
> bash tools/lab-reset.sh          # lists only
> bash tools/lab-reset.sh --yes    # removes what was listed
> ```
> **VMs:** in VirtualBox, restore each VM's clean snapshot (this discards changes made since the snapshot).

> Time: ~60 min. **Legal-only:** scan **only** your Level 2 lab VMs (`192.168.56.0/24`) or the disposable container below. Never a real or public IP.

You run everything **from Kali** (`192.168.56.10`), the attacker bench. Targets are **Metasploitable 2** (`192.168.56.20`) and your **Ubuntu target** (`192.168.56.30`) from `LEVEL-2-LAB-SETUP.md`. If your VMs aren't built yet, Part A gives you a 2-minute disposable target so you can start now.

> 🚪 **Start here:** open [`visual-lesson.html`](visual-lesson.html) in a browser, or in VS Code with Microsoft's **Live Preview** (scan simulator, defence switches, missions, questions). GitHub and the "HTML Preview" extension show it empty, because they block scripts. Every command with its flags and real output: [`06-commands.md`](06-commands.md).
>
> The outputs on this page were recorded on a local practice target (`127.0.0.1`), so your addresses, versions and open ports will differ. Port 8000 is open on `.30` only while you run a test web server there.

Each command block carries a **banner** showing where it runs and what it hits:

```
▶ Kali 192.168.56.10  →  TARGET      # attacker box → what it scans
```

---

## Contents

- [Goal & environment](#goal--environment)
- [Part A — See it: your first scan (fast win)](#part-a--see-it-your-first-scan-fast-win)
- [Part B — Do it: discover, scan, identify](#part-b--do-it-discover-scan-identify)
- [Part C — Chain it: NSE, OS, save & parse](#part-c--chain-it-nse-os-save--parse)
- [Part D — Detect & fix: the defender's side](#part-d--detect--fix-the-defenders-side)
- [Cleanup](#cleanup)

---

## Goal & environment

**Goal:** go from an IP range to a parsed inventory of every open port, its service and exact version — and then see the *same scan* from the defender's side.

- **Attacker:** Kali, `192.168.56.10`. Nmap is pre-installed (`nmap --version`).
- **Targets:** Metasploitable 2 `.20` (a wall of old services), Ubuntu `.30` (a hardened-ish modern host) — the contrast *is* the lesson.
- **Snapshot:** scanning doesn't change the targets, so no snapshot needed this week. (Later weeks that modify a target will say so.)

---

## Part A — See it: your first scan (fast win)

🎬 **Watch first (replay of a real scan, slowed down):** Kali knocks on three doors. The target sees each packet. `[S]` = SYN, `[S.]` = SYN-ACK, `[R.]` = RST.

![Two terminals: Nmap scans ports 22, 23 and 3306 while tcpdump on the target shows each packet](img/term-three-answers.gif)

**Option 1 — real lab (preferred):** from Kali, scan the Ubuntu target.

```
▶ Kali 192.168.56.10  →  Ubuntu .30
nmap 192.168.56.30
```

**Option 2 — no VMs yet? disposable target in 2 minutes.** On your WSL Ubuntu, from this week's folder:

```bash
cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-2-core-practitioner/week-12-network-scanning-enumeration
bash start-lab.sh            # launches a throwaway container, drops you in a shell
# inside the container:
bash /lab/setup.sh           # installs nmap + a few target services on 127.0.0.1
nmap 127.0.0.1               # scan the box itself — your first target
```

**What you should see** (the disposable target, or a similar shape on `.30`):

```
PORT     STATE SERVICE
22/tcp   open  ssh
80/tcp   open  http
8000/tcp open  http-alt
Not shown: 998 closed tcp ports (reset)
```

Three **open** ports, the rest **closed**. That one screen is the whole idea: a scan converts an address into a list of doors. Now let's identify what's behind them.

---

## Part B — Do it: discover, scan, identify

### B1 · Host discovery — who's alive on the lab net?

```
▶ Kali 192.168.56.10  →  whole lab subnet
nmap -sn 192.168.56.0/24          # -sn = ping sweep, NO port scan
```

**What you should see:** the live hosts — `192.168.56.1` (your host), `.10` (Kali itself), `.20`, `.30`. `-sn` is how you find targets before touching a single port. On this LAN it's using **ARP**, which is fast and reliable.

### B2 · Full TCP scan of each target — read the contrast

```
▶ Kali 192.168.56.10  →  Metasploitable .20
sudo nmap -sS 192.168.56.20       # -sS = SYN/half-open (needs root); default when root
```

Metasploitable 2 answers with a **wall of open ports** — typically:

```
PORT     STATE SERVICE
21/tcp   open  ftp
22/tcp   open  ssh
23/tcp   open  telnet
25/tcp   open  smtp
80/tcp   open  http
139/tcp  open  netbios-ssn
445/tcp  open  microsoft-ds
3306/tcp open  mysql
5432/tcp open  postgresql
8180/tcp open  unknown
... (20+ ports)
```

```
▶ Kali 192.168.56.10  →  Ubuntu .30
sudo nmap -sS 192.168.56.30
```

The Ubuntu target shows a **handful** — `22/ssh`, `80/http`. **That difference is attack surface made visible:** the 2010 box is a city of unlocked doors; the modern, minimal host is a locked building with two. Everything in Level 1's hardening was about turning the first into the second.

> `-sS` vs `-sT`: with root, `-sS` (half-open) is the quiet default. Without root (`nmap` as a normal user), Nmap uses `-sT` (full connect) — same ports found, one more packet per open port. You used `-sT` in Week 10 because you weren't root.

### B3 · Service & version detection — what *exactly* is behind each port?

🎬 **Watch first:** `-sV` finds the version, and the web server's log shows Nmap's visit.

![Two terminals: an Nmap version scan, and the web server log filling with Nmap requests](img/term-versions.gif)

```
▶ Kali 192.168.56.10  →  Ubuntu .30
nmap -sV -p 22,80,8000 192.168.56.30
```

**Verified output** (from the matching services — your versions will differ by package):

```
PORT     STATE SERVICE VERSION
22/tcp   open  ssh     OpenSSH 9.6p1 Ubuntu 3ubuntu13.20 (Ubuntu Linux; protocol 2.0)
80/tcp   open  http    nginx 1.24.0 (Ubuntu)
8000/tcp open  http    SimpleHTTPServer 0.6 (Python 3.13.17)
Service Info: OS: Linux; CPE: cpe:/o:linux:linux_kernel
```

On **Metasploitable `.20`**, `-sV` reveals the museum — iconic lines like `vsftpd 2.3.4`, `OpenSSH 4.7p1`, `Apache httpd 2.2.8`, `MySQL 5.0.51a`. **Those exact versions are the prize:** each maps to a CPE and a list of CVEs. "80/tcp open" is a door; "Apache 2.2.8" is a door with a published lock-picking guide.

**Read the command:** `-sV` adds *version detection* on top of the port scan — Nmap connects, reads the banner, and probes until a signature matches. `-p 22,80,8000` limits it to those ports so it's fast.

---

## Part C — Chain it: NSE, OS, save & parse

### C1 · NSE default scripts — `-sC`

```
▶ Kali 192.168.56.10  →  Ubuntu .30
nmap -sC -sV -p 22,80 192.168.56.30
```

**Verified output:**

```
PORT   STATE SERVICE VERSION
22/tcp open  ssh     OpenSSH 9.6p1 Ubuntu 3ubuntu13.20 (Ubuntu Linux; protocol 2.0)
| ssh-hostkey:
|   256 77:72:f3:5c:94:43:1d:c5:... (ECDSA)
|_  256 56:0b:18:68:41:e4:8f:c0:... (ED25519)
80/tcp open  http    nginx 1.24.0 (Ubuntu)
|_http-title: Welcome to nginx!
|_http-server-header: nginx/1.24.0 (Ubuntu)
```

`-sC` ran the **`default`** NSE category: it grabbed the SSH host keys, the web page title, and the server header — enumeration you'd otherwise do by hand. The `|` and `|_` lines are NSE script output hanging off each port.

### C2 · A targeted script — enumerate the web server

```
▶ Kali 192.168.56.10  →  Ubuntu .30
nmap --script http-headers,http-enum -p 80 192.168.56.30
```

**Verified output (http-headers):**

```
80/tcp open  http
| http-headers:
|   Server: nginx/1.24.0 (Ubuntu)
|   Date: Sun, 22 Nov 2026 13:15:44 GMT
|   Content-Type: text/html
|   Content-Length: 615
|_  (Request type: HEAD)
```

`--script <name>` runs exactly the scripts you name. `http-enum` probes for common paths (`/admin`, `/backup`, …); on Metasploitable's web apps it finds plenty, on a bare nginx it finds little — both are useful answers.

### C3 · OS detection — `-O`

```
▶ Kali 192.168.56.10  →  Ubuntu .30   (needs root)
sudo nmap -O -p 22,80 192.168.56.30
```

**Verified output:**

```
Aggressive OS guesses: Linux 5.0 - 5.7 (97%), Linux 3.1 (95%), Linux 3.2 (95%), ...
```

It's a **best-effort guess** from TCP/IP stack behaviour, given as a percentage — never treat it as fact, but "Linux 5.x, 97%" is a solid lead.

### C4 · Save everything, then let code read it (the automation spine)

Scan once, save in all formats, parse with Python — this is the Level 2 habit of *not* eyeballing output.

```
▶ Kali 192.168.56.10  →  Ubuntu .30
nmap -sV -oA scan_ubuntu 192.168.56.30      # -oA writes .nmap (human), .gnmap (grep), .xml (code)
ls scan_ubuntu.*                            # scan_ubuntu.nmap  scan_ubuntu.gnmap  scan_ubuntu.xml
python3 demo/parse_nmap.py scan_ubuntu.xml --csv inventory.csv
```

**Verified parser output** (run against the saved XML):

```
=== 192.168.56.30 — 3 open port(s) ===
       PORT  SERVICE      VERSION
     22/tcp  ssh          OpenSSH 9.6p1 Ubuntu 3ubuntu13.20
     80/tcp  http         nginx 1.24.0
   8000/tcp  http         SimpleHTTPServer 0.6
  FINDINGS:
    - port 22: exact version exposed -> 'OpenSSH 9.6p1 ...' (map to CVEs; hide/patch)
    - port 80: web service -> follow up with http-enum / http-title / a browser
```

`-oX`/`-oA` emits stable XML; `parse_nmap.py` reads it into an inventory, a CSV, and a findings list. Run that against a whole `/24` and you've automated the enumeration, not repeated it by hand. (It only reads a file — safe to run anywhere.)

---

## Part D — Detect & fix: the defender's side

You just made a lot of noise. Now flip to blue team — **what did that scan look like from the target, and how do you shrink what it found?**

### D1 · See the scan from the inside (reduce surface)

```
▶ on the TARGET (Ubuntu .30 or the container)
sudo ss -tlnp                       # BEFORE: what's listening, and on which address?
```

The `0.0.0.0:8000` line is the lesson from Week 10, now in a scan: `python3 -m http.server` binds **all interfaces**, so Nmap found it from `.10`. Bind it to loopback and the attacker can't reach it:

```
# AFTER: start it on localhost only, then re-scan from Kali
python3 -m http.server 8000 --bind 127.0.0.1 &
```

```
▶ Kali 192.168.56.10  →  Ubuntu .30
nmap -p 8000 192.168.56.30          # now: 8000/tcp  closed
```

**Before:** 3 open ports. **After:** 2. You removed a door by binding it to loopback — the cheapest hardening there is, and you *proved* it with a re-scan.

### D2 · Spot the scan in the logs (early warning)

🎬 **Watch first:** one scan, counted from the target's side.

![Two terminals: a default Nmap scan, and the target counting 1001 SYN packets from one address](img/term-catch-scan.gif)

A SYN scan hammers many ports in seconds — a pattern you can detect. On the target:

```
▶ on the TARGET
# start this first, then scan from Kali within 10 seconds (check your card's name with: ip a)
sudo timeout 10 tcpdump -lnni enp0s8 'tcp[tcpflags] == tcp-syn' | cut -d' ' -f3 | cut -d. -f1-4 | grep . | sort | uniq -c
# -> 1001 192.168.56.10      about 1,000 new connections from one address = a scan

# the service log sees far less. Only -sV left a line when we tested:
sudo grep 'Connection closed by' /var/log/auth.log | tail
```

> **Tested:** with OpenSSH 9.6 at the default log level, `-sS` and a plain `-sT` of port 22 wrote **nothing** to the SSH log; `-sV` wrote one line. So watch the network, not only the service log.

A burst of connections across many ports from one source IP in a short window **is** the signature — the same shape you'll write as a real detection rule in Level 3's SIEM. Scanning is loud; that loudness is a gift to the defender.

### D3 · The deeper fix — don't volunteer your version

`-sV` worked because services **announce their exact version** in the banner (the `Server: nginx/1.24.0 (Ubuntu)` header). You can suppress that (e.g. nginx `server_tokens off;`) so the attacker sees `Server: nginx` with no version — a small but real speed-bump between "open port" and "CVE list." The real fix is still to *patch*; hiding the banner only buys time.

---

## Cleanup

```bash
# disposable container: just type exit — it's destroyed (--rm), services and all
exit
# VM lab: nothing to revert (scanning changed nothing). If you bound http.server to localhost, that's a keeper.
# saved scan files (scan_ubuntu.*, inventory.csv) — keep them; they're evidence for your write-up.
```

**You've done it** when you can: sweep a subnet for live hosts, scan a target, name the exact service/version behind each open port, run an NSE script, save and parse the output with `parse_nmap.py`, and then *shrink* the surface and prove it with a re-scan.
