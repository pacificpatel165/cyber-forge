# Week 12 · Network scanning & enumeration — Practice session

> Time: ~30–45 min. Do one guided drill, then one from-memory drill. Legal targets only.

## Do this

- [ ] **Guided room — TryHackMe "Nmap" (free).** Room: `tryhackme.com/room/furthernmap` (the "Further Nmap" / Nmap room). It walks `-sS` vs `-sT` vs `-sU`, `-sV`, `-O`, NSE and timing, with a target box THM provides — so it's fully legal practice against their lab, not yours. Work through the port-scanning and NSE tasks.
- [ ] **From-memory drill on YOUR lab (no notes).** From Kali, against `192.168.56.20` and `.30`, reproduce the whole chain without looking at `02-lab.md`:
  1. `nmap -sn 192.168.56.0/24` — list the live hosts.
  2. `sudo nmap -sS 192.168.56.20` — scan Metasploitable; eyeball the open ports.
  3. `nmap -sV -oA scan_meta 192.168.56.20` — identify versions, save output.
  4. `python3 demo/parse_nmap.py scan_meta.xml --csv meta.csv` — parse to an inventory.
  5. Pick one open service and run a matching NSE script (e.g. `--script ftp-anon` on 21, or `--script http-enum` on 80).
  6. Write the three most interesting findings into `notes.md` in your own words.

## Success criteria

You can, unaided, go from a bare subnet to a **parsed CSV inventory** of one target, name the exact version of at least three services, and explain for one of them *why that version matters* (what an attacker would do next with it). Bonus: you bound one of your own exposed services to loopback and proved it disappeared from a re-scan.

## Optional — revisit later

- [ ] *Optional:* HTB "Starting Point" machines use this exact enumeration flow as step one — natural practice once you reach Level 3.
- [ ] *Optional:* read the NSE script categories list (`ls /usr/share/nmap/scripts/ | head`, and `nmap --script-help "http-*"`) — you don't need them all now; just know the `vuln` and `discovery` categories exist for later weeks.

## Blockers / notes

-
