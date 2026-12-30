# Week 13 · Traffic analysis — my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### Capture filter vs display filter (one line each)
- capture filter (BPF) —
- display filter —


### The cleartext credential I recovered (and why base64 ≠ encryption)


### conn_state cheat: SF / S0 / REJ — what each means


### Normal vs suspicious flow shapes (scan / beacon / exfil)


### What broke / gotchas (mine)


### Follow-ups / questions for next week (Layer-2 & LAN attacks)


---

# Glossary — abbreviations & keywords

| Term | Meaning |
|---|---|
| **pcap** | packet capture file / the `libpcap` library |
| **tcpdump** | CLI capture tool (capture only) |
| **Wireshark / tshark** | capture + decode; GUI / CLI (the microscope) |
| **Zeek** | network monitor that writes structured per-flow logs (the satellite) |
| **BPF** | Berkeley Packet Filter — the *capture* filter language, runs in-kernel |
| **display filter** | Wireshark post-capture filter (`http.request.method=="POST"`) |
| **Follow TCP Stream** | reassemble a conversation into readable text |
| **conn.log** | Zeek's one-line-per-connection log |
| **conn_state** | SF (normal) / S0 (SYN, no reply) / REJ (rejected) / RSTO / … |
| **history** | Zeek per-flow letters: S syn, h syn-ack, A ack, D data, F fin, R rst |
| **zeek-cut** | select conn.log columns by field name |
| **SPAN / TAP** | switch mirror port / physical tap — how you get a traffic copy |
| **cleartext** | FTP / Telnet / HTTP / SNMPv1-2 — data readable on the wire |
| **SNI** | Server Name Indication — the hostname, visible even inside TLS |

# Reference

## 1. Install the tools (on Kali)

```bash
# Wireshark/tshark are pre-installed on Kali. If not:
sudo apt install -y wireshark tshark tcpdump
# Zeek (one-time): try the distro package first
sudo apt install -y zeek || echo "not packaged -> use the official OBS repo below"
# official repo (pick the line matching your base, e.g. xUbuntu_24.04 / Debian_12):
#   echo 'deb http://download.opensuse.org/repositories/security:/zeek/xUbuntu_24.04/ /' | sudo tee /etc/apt/sources.list.d/zeek.list
#   curl -fsSL http://download.opensuse.org/repositories/security:/zeek/xUbuntu_24.04/Release.key | gpg --dearmor | sudo tee /etc/apt/trusted.gpg.d/zeek.gpg >/dev/null
#   sudo apt update && sudo apt install -y zeek
# add zeek to PATH if needed:  export PATH=$PATH:/opt/zeek/bin
```

## 2. Capture

```bash
sudo tcpdump -i eth1 -w cap.pcap                 # capture the host-only NIC (Ctrl-C to stop)
sudo tcpdump -i eth1 'tcp port 21 or tcp port 80' -w cap.pcap   # BPF capture filter
tshark -i eth1 -w cap.pcap                        # tshark can capture too
```

## 3. Read packets (Wireshark / tshark display filters)

```bash
tshark -r cap.pcap | head                          # one line per packet
tshark -r cap.pcap -Y "tcp.flags.syn==1 && tcp.flags.ack==0" | wc -l   # scan: SYN probes
tshark -r cap.pcap -Y "tcp.flags.reset==1" | wc -l                      # RSTs (closed ports)
tshark -r cap.pcap -Y 'http.request.method=="POST"' -T fields -e urlencoded-form.key -e urlencoded-form.value
tshark -r cap.pcap -Y "http.authorization" -T fields -e http.authorization   # base64 -> decode it
tshark -r cap.pcap -q -z conv,tcp                  # TCP conversations (flow summary)
tshark -r cap.pcap -q -z follow,tcp,ascii,0        # follow stream #0 as text
```

## 4. Flows with Zeek

```bash
zeek -r cap.pcap                                   # -> conn.log http.log dns.log ssl.log ...
awk -F'\t' '!/^#/ {print $3,$6,$7,$8,$12}' conn.log | column -t   # orig, port, proto, service, state
python3 demo/flow_analyze.py conn.log              # flag scan fan-out + cleartext services
# (no Zeek yet? use demo/samples/conn.log)
```

## 5. conn_state quick table

| state | meaning |
|---|---|
| **SF** | normal: established and cleanly closed (a real session) |
| **S0** | SYN sent, nothing back (probe to a filtered/dead port) — scan |
| **REJ** | rejected with RST (probe to a closed port) — scan |
| **RSTO / RSTR** | reset by originator / responder mid-flow |
| **history** | `ShADadFf` = full session; `S` = just a SYN; letters tell the story |

## 6. Gotchas

| Symptom | Cause | Fix |
|---|---|---|
| capture is empty | wrong interface, or no traffic on it | pick the host-only NIC (`ip a` → `eth1`); generate traffic while capturing |
| `tcpdump: permission denied` | capture needs privilege | `sudo tcpdump ...` (or add yourself to the `wireshark`/`pcap` group) |
| display filter rejected (red bar) | used BPF syntax in the display box | display uses Wireshark syntax: `tcp.port==80`, not `tcp port 80` |
| only see my own traffic on a switch | switches don't flood unicast | use a SPAN/mirror port or a TAP; the host-only lab shares one wire, so it's fine there |
| `zeek: command not found` | not packaged / not on PATH | install via OBS repo; `export PATH=$PATH:/opt/zeek/bin` |
| SSH/HTTPS stream is gibberish | it's encrypted — working as intended | you get metadata only; that's the point of encryption |

## 7. Tie-in + where this goes

- **NETCONF/NMS lens:** Wireshark = the protocol analyzer you've used to debug SIP/RTSP/NETCONF, now aimed at an adversary; Zeek `conn.log` = flow records / CDRs for the whole network.
- **Last week (scanning):** the 74 SYN / 71 RST you capture here is the *wire view* of Week 12's `-sS`/`-sT` scan.
- **Level 1 crypto:** reading an FTP password (and base64-decoding Basic Auth) is *why* we encrypt — the cleartext-vs-TLS contrast made visible.
- **Next week (Layer-2 & LAN attacks):** you'll *manipulate* the wire (ARP spoofing) and capture the traffic you redirected.
- **Level 3 (SIEM):** ship Zeek logs to Elastic; the `flow_analyze.py` scan check becomes a standing detection rule.
- **AI/ML spine:** `conn.log` rows are feature vectors — scan = fan-out anomaly, beacon = periodicity, exfil = volume; keep captures as labelled training data.


## Findings from the visual-lesson build (30 Dec 2026)

- The sample `traffic.pcap` was recorded on 127.0.0.1; `conn.log` uses 192.168.56.x and is a separate sample, so their counts differ.
- `demo/samples/*.pcap` and `*.log` are ignored by `.gitignore`, so a fresh clone does not contain them.
