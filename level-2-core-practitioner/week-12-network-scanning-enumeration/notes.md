# Week 12 · Network scanning & enumeration — my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### The three port states (open / closed / filtered) — what each means


### -sT vs -sS vs -sU (one line each)
- -sT —
- -sS —
- -sU —


### The one version string that surprised me (and why it matters)


### What broke / gotchas (mine)


### Follow-ups / questions for next week (traffic analysis)


---

# Glossary — abbreviations & keywords

| Term | Meaning |
|---|---|
| **Nmap** | Network Mapper — the scanner |
| **NSE** | Nmap Scripting Engine (Lua scripts; `-sC` = the `default` category) |
| **host discovery** | finding live IPs before port-scanning (`-sn`, ARP on a LAN) |
| **port state** | open (service answers) / closed (host sends RST) / filtered (firewall drops) |
| **three-way handshake** | TCP `SYN → SYN-ACK → ACK` |
| **-sT connect scan** | full handshake via the OS; no root; noisy |
| **-sS SYN / half-open** | SYN, read reply, RST before completing; needs root; quiet; the root default |
| **-sU UDP scan** | infers state from silence vs ICMP unreachable; slow (DNS/SNMP/DHCP) |
| **-sV** | service & version detection (banner + `nmap-service-probes`) |
| **-O** | OS fingerprinting from TCP/IP stack behaviour (a % guess) |
| **CPE** | Common Platform Enumeration id, e.g. `cpe:/a:openbsd:openssh:9.6p1` |
| **CVE** | Common Vulnerabilities and Exposures — a catalogued flaw |
| **-oA / -oX / -oG** | save output: all formats / XML (for code) / grepable |
| **attack surface** | the sum of reachable services — what a scan measures |
| **server_tokens off** | nginx directive to stop leaking the version in the banner |

# Reference

## 1. Lab (run from Kali, against your VM targets)

```bash
nmap --version                               # confirm Nmap is there
# no VMs yet? disposable local target (on WSL):
cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-2-core-practitioner/week-12-network-scanning-enumeration
bash start-lab.sh ; bash /lab/setup.sh       # services on 127.0.0.1, then: nmap -sV 127.0.0.1
```

## 2. Discover + scan

```bash
nmap -sn 192.168.56.0/24                      # host discovery only (who's alive)
sudo nmap -sS 192.168.56.20                   # SYN/half-open scan (root); default when root
nmap -sT 192.168.56.20                        # connect scan (no root, noisier)
nmap -F 192.168.56.20                         # fast: top 100 ports
nmap -p- 192.168.56.20                        # ALL 65535 ports (slow, thorough)
sudo nmap -sU --top-ports 20 192.168.56.20    # UDP (slow): DNS/SNMP/DHCP live here
```

## 3. Identify (version, scripts, OS)

```bash
nmap -sV -p 22,80 192.168.56.30               # service + exact version
nmap -sC -sV 192.168.56.30                    # + default NSE scripts (ssh-hostkey, http-title...)
nmap --script http-enum,http-headers -p 80 192.168.56.30
nmap --script ftp-anon -p 21 192.168.56.20    # e.g. anonymous FTP check on Metasploitable
sudo nmap -O 192.168.56.30                     # OS guess (needs root)
ls /usr/share/nmap/scripts/ | head            # the NSE script library
```

## 4. Save + parse (automation spine)

```bash
nmap -sV -oA scan_meta 192.168.56.20          # writes .nmap .gnmap .xml
python3 demo/parse_nmap.py scan_meta.xml --csv meta.csv
grep -v '^#' scan_meta.gnmap                   # quick one-line-per-host view
```

## 5. Defender's side (reduce + detect)

```bash
sudo ss -tlnp                                  # on the TARGET: what's listening, on which address?
python3 -m http.server 8000 --bind 127.0.0.1 & # bind to loopback -> vanishes from a remote scan
nmap -p 8000 192.168.56.30                      # prove it: now closed/filtered
# spot a scan on the wire (start it, then scan from Kali):
sudo timeout 10 tcpdump -lnni enp0s8 'tcp[tcpflags] == tcp-syn' | cut -d' ' -f3 | cut -d. -f1-4 | grep . | sort | uniq -c
# what changed between two saved scans:
ndiff before.xml after.xml
```

## 6. Gotchas

| Symptom | Cause | Fix |
|---|---|---|
| `nmap -sS` → "requires root privileges. QUITTING!" | SYN scan needs raw sockets; Nmap stops, it does not switch to `-sT` by itself | `sudo nmap -sS ...`, or run plain `nmap` / `-sT` |
| tiny lab, but the scan hangs ~13 s | waiting for a DNS server that never answers | add `-n` (14.37 s → 1.37 s in our test) |
| scan leaves no line in `auth.log` | sshd logs neither `-sS` nor a plain `-sT` at the default level | count SYN packets with `tcpdump` instead (section 5) |
| UDP port shows `open\|filtered` | silence: UDP cannot tell the two apart | add `-sV`, or a script, to make the service answer |
| scan finds nothing on `.20`/`.30` | wrong host-only IP, or VM powered off | check IPs with `ip a`/`ifconfig`; `nmap -sn 192.168.56.0/24` to confirm they're up |
| `-O` gives several guesses | OS detection is statistical | treat the top % as a lead, not a fact; a firewall/NAT distorts it |
| nginx won't start in container: `Address family not supported` | container has no IPv6, config has `listen [::]:80` | `sed -i '/listen \[::\]/d' /etc/nginx/sites-enabled/default` (baked into setup.sh) |
| `sshd` won't start: missing dir | no `/run/sshd` | `mkdir -p /run/sshd` then `/usr/sbin/sshd` (baked into setup.sh) |
| `-sV` prints a version but it's wrong | banner spoofed / odd service | raise `--version-intensity 9`, or confirm with an NSE script / a real client |
| scanning is slow | default timing / all ports | `-T4`, `-F` or `--top-ports N`; full `-p-` only when you need it |

## 7. Tie-in + where this goes

- **NETCONF/NMS lens:** `-sn` ≈ an ARP/SNMP sweep of a management subnet; `-sV` ≈ the NETCONF `<hello>` capabilities exchange (the device volunteers what it is); "filtered" ≈ an ACL dropping your probe. Management planes are high-value surface — segment them (host-only/out-of-band), NACM-gate them (Week 8), never let an untrusted party `-sV` them.
- **Next week (traffic analysis):** capture the packets a scan generates and read them in Wireshark/Zeek — you'll *see* the SYN/RST half-open pattern on the wire.
- **Automation spine:** `-oX` + `parse_nmap.py` is the start; by Level 3 you parse a whole `/24` and feed it to detections.
- **AI/ML spine:** keep this week's captures/flow logs as labelled training data ("this window = a scan") for the anomaly-detection model you build later.
