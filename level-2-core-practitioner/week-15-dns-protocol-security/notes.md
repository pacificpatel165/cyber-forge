# Week 15 · DNS & protocol security — my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### Why a DNS answer is accepted (the 3 matches) — and why on-path spoofing is trivial


### DNSSEC vs DoT/DoH — what each one actually protects
- DNSSEC —
- DoT / DoH —


### SNMP: what `community public` leaked on my box, and the fix


### SNMPv3 authPriv vs v2c (one line)


### What broke / gotchas (mine)


### Follow-ups / questions for next week (firewalls & segmentation)


---

# Glossary — abbreviations & keywords

| Term | Meaning |
|---|---|
| **DNS** | Domain Name System — name → IP, mostly UDP/53, cleartext |
| **resolver** | the recursive server that looks names up for you |
| **transaction ID** | 16-bit value a DNS reply must echo to be accepted |
| **cache poisoning** | inject a forged answer a resolver caches + serves |
| **Kaminsky** | off-path poisoning by racing/guessing the txid (fixed by source-port randomisation) |
| **DNSSEC** | signs records (RRSIG → ZSK → KSK → DS → root); authenticity, NOT privacy; `ad` flag |
| **DoT / DoH** | DNS over TLS (853) / HTTPS (443) — encrypts the query |
| **SNMP** | management protocol, UDP/161 |
| **community string** | v1/v2c cleartext credential (`public` read, `private` write) |
| **MIB / OID** | the data tree SNMP reads / an object's id |
| **SNMPv3 / USM / authPriv** | per-user auth (SHA) + encryption (AES) |
| **NETCONF / RESTCONF** | secure config over SSH (830) / HTTPS, YANG-modelled, NACM-gated |
| **OOB** | out-of-band — a separate management network |

# Reference

## 1. See DNS (cleartext, unauthenticated)

```bash
dig bank.example.com                 # QUESTION/ANSWER sections, TTL, resolver
dig +short bank.example.com          # just the IP(s)
dig +dnssec cloudflare.com | grep -E 'flags:|RRSIG'   # 'ad' flag = validated
python3 demo/craft_dns.py            # SHOW the query + forged answer (sends nothing)
```

## 2. DNS spoof via the MITM (lab only)

```bash
sudo bettercap -iface eth1
#  > set arp.spoof.targets 192.168.56.30 ; arp.spoof on
#  > set dns.spoof.domains bank.example.com ; set dns.spoof.address 192.168.56.10 ; dns.spoof on
# classic:  ettercap -T -M arp /192.168.56.30// -P dns_spoof   (etter.dns: bank.example.com A 192.168.56.10)
dig +short bank.example.com          # on victim: BEFORE real IP -> AFTER 192.168.56.10 (Kali)
```

## 3. Detect the spoof

```bash
sudo tcpdump -i eth1 -w dns.pcap udp port 53
python3 demo/dns_monitor.py dns.pcap --resolver 192.168.56.1        # flags conflicting IPs
python3 demo/dns_monitor.py demo/samples/dns-spoof.pcap --resolver 192.168.56.1
```

## 4. Encrypt DNS so the spoof fails (DoT via systemd-resolved)

```bash
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nDNS=1.1.1.1\nDNSOverTLS=yes\n' | sudo tee /etc/systemd/resolved.conf.d/dot.conf
sudo systemctl restart systemd-resolved
resolvectl status | grep -i "over TLS"      # +DNSOverTLS ; queries now ride TLS/853, not cleartext 53
```

## 5. SNMP — the leak, and the fix (your turf)

```bash
# the leak (v2c, cleartext community):
echo 'rocommunity public 127.0.0.1' | sudo tee /etc/snmp/snmpd.conf ; sudo systemctl restart snmpd
snmpwalk -v2c -c public 192.168.56.30 system           # reads sysDescr/Contact/Name/Location
sudo tcpdump -i eth1 -w snmp.pcap udp port 161 &        # then re-run snmpwalk
tshark -r snmp.pcap -Y snmp -T fields -e snmp.community | sort -u   # -> public  (CLEARTEXT)
# the fix (v3 authPriv, encrypted):
echo 'createUser snmpadmin SHA "authP@ss123" AES "privP@ss123"' | sudo tee -a /var/lib/snmp/snmpd.conf
echo 'rouser snmpadmin authPriv' | sudo tee /etc/snmp/snmpd.conf ; sudo systemctl restart snmpd
snmpget -v3 -l authPriv -u snmpadmin -a SHA -A 'authP@ss123' -x AES -X 'privP@ss123' 192.168.56.30 sysName.0
snmpget -v2c -c public 192.168.56.30 sysName.0          # old way now TIMES OUT
```

## 6. Gotchas

| Symptom | Cause | Fix |
|---|---|---|
| `snmpwalk system` prints nothing but numeric OIDs work | MIB names not loaded | `export MIBS=ALL` or comment `mibs :` in `/etc/snmp/snmp.conf`; or walk numeric OIDs |
| DNS spoof has no effect | not on-path, or victim caches the old answer | ensure ARP MITM is up (Week 14); flush the victim's DNS cache (`resolvectl flush-caches`) |
| spoof still works after enabling DoT | app didn't use systemd-resolved, or wasn't restarted | confirm `resolvectl status` shows `+DNSOverTLS`; some apps have their own resolver |
| `dig +dnssec` shows no `ad` flag | the zone isn't signed, or your resolver doesn't validate | test a known-signed zone (cloudflare.com); use a validating resolver |
| SNMPv3 `Unknown user name` | `createUser` not consumed / wrong config file | add it to `/var/lib/snmp/snmpd.conf` while snmpd is stopped, then start |
| community still readable after "fix" | left `rocommunity` in the config | remove all v1/v2c lines; `rouser ... authPriv` only |

## 7. Tie-in + where this goes

- **Your SNMP/NETCONF background:** the cleartext community you've configured is a sniffable credential; SNMPv3 authPriv and NETCONF-over-SSH (NACM-gated, Week 8) are the secure plane you built at scale — now understood as controls with a threat model.
- **Last week (L2):** rogue DHCP hands out a rogue DNS; ARP MITM is what makes the on-path DNS spoof possible — Weeks 14–15 chain.
- **Level 1 PKI (Week 5):** a valid TLS cert is what makes a DNS spoof fail loudly — DNS gets you the IP, TLS authenticates the server.
- **Next week (firewalls & segmentation):** out-of-band management and ACLs keep these high-value protocols unreachable — the isolation half of the fix.
- **AI/ML spine:** DNS is the richest cheap telemetry — DGA, tunneling, beaconing detection; and SNMP/NETCONF access anomalies run on telemetry you've shipped.
- **Level 3 (SIEM):** ship `dns_monitor` findings + SNMP-source alerts to Elastic as standing detections.


## Findings from the visual-lesson build (30 Dec 2026)

- Symptom: `snmpwalk` from Kali times out. Cause: `rocommunity public 127.0.0.1`. Fix: allow the lab subnet or Kali's address.
- If `snmpwalk ... system` says "Unknown Object Identifier", use the number `1.3.6.1.2.1.1` (MIB files not installed).
- `dnsspoof` did not answer a `dig` query carrying the default EDNS record; `dig +noedns` was answered.
- A host-only `.1` does not serve DNS by itself.
