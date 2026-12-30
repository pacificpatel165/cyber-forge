# Week 13 · Traffic analysis — Lab

> [!IMPORTANT]
> **Start clean, even if you jumped straight to this week.**
> **You need:** The VM lab for live capture, or only the sample files in demo/samples.
> From the repo folder, list leftovers from any week, then remove them:
> ```bash
> bash tools/lab-reset.sh          # lists only
> bash tools/lab-reset.sh --yes    # removes what was listed
> ```
> **VMs:** in VirtualBox, restore each VM's clean snapshot (this discards changes made since the snapshot).

> 🚪 **Start here:** open [`visual-lesson.html`](visual-lesson.html) in a browser, or in VS Code with Microsoft's **Live Preview**. GitHub shows HTML as source, so use the animations below there. Every command with its flags: [`06-commands.md`](06-commands.md).

> Time: ~60 min. **Legal-only:** capture **only** your own lab wire (`192.168.56.0/24`) or the provided pcap. Never capture a network you don't own.

You work **from Kali** (`192.168.56.10`), capturing the host-only wire it shares with the targets. A ready-made capture (`demo/samples/traffic.pcap`) lets you start analysis immediately — no live capture needed for Part A.

Banner convention (same as Week 12):

```
▶ Kali 192.168.56.10  :  what you run / capture
```

---

## Contents

- [Goal & environment](#goal--environment)
- [Part A — See it: read a capture (fast win)](#part-a--see-it-read-a-capture-fast-win)
- [Part B — Do it: live capture, follow a stream, catch a cleartext login](#part-b--do-it-live-capture-follow-a-stream-catch-a-cleartext-login)
- [Part C — Chain it: Zeek turns packets into flows](#part-c--chain-it-zeek-turns-packets-into-flows)
- [Part D — Detect & fix: normal vs suspicious](#part-d--detect--fix-normal-vs-suspicious)
- [Cleanup](#cleanup)

---

## Goal & environment

**Goal:** read a scan and a cleartext login off the wire with Wireshark, then summarise the *same* traffic into Zeek flow logs and flag the suspicious ones with code.

- **Tools on Kali:** `wireshark`/`tshark` (pre-installed), `tcpdump`, and `zeek` (one-time install — see Part C / notes).
- **Sample capture:** `demo/samples/traffic.pcap` — a real capture containing an Nmap scan, normal HTTP, and a cleartext credential POST. Use it when you don't want to capture live.
- **No snapshot needed:** capturing/reading traffic changes nothing on the targets.

---

## Part A — See it: read a capture (fast win)

Analyse the provided capture — no setup, instant payoff.

```
▶ Kali 192.168.56.10  :  read the sample pcap
tshark -r demo/samples/traffic.pcap | head            # one line per packet
```

Now pull the **scan signature** straight out of it — lone SYNs (connection attempts) and the RSTs that closed ports fire back:

```
tshark -r demo/samples/traffic.pcap -Y "tcp.flags.syn==1 && tcp.flags.ack==0" | wc -l    # SYN probes
tshark -r demo/samples/traffic.pcap -Y "tcp.flags.reset==1" | wc -l                        # RSTs back
```

**Verified output:**

```
74      <- 74 lone SYNs: one host knocking on many ports
71      <- 71 RSTs: closed ports slamming the door
```

74 connection attempts and 71 rejections in a fraction of a second, from one source — that shape **is** a port scan, and you just read it off the wire. `-Y` is a *display filter*; `tcp.flags.syn==1 && tcp.flags.ack==0` means "a SYN that isn't a SYN-ACK" — i.e. a fresh probe.

---

## Part B — Do it: live capture, follow a stream, catch a cleartext login

### B1 · Capture your own scan, live

Open two shells on Kali. In the first, capture; in the second, scan.

```
▶ Kali 192.168.56.10  :  shell 1 — capture the lab wire
sudo tcpdump -i eth1 -w myscan.pcap          # eth1 = your host-only NIC; Ctrl-C to stop
```
```
▶ Kali 192.168.56.10  :  shell 2 — generate traffic
nmap -sT 192.168.56.20                        # scan Metasploitable while capturing
```

Stop the capture (Ctrl-C), then open it in the GUI: `wireshark myscan.pcap &`. In the filter bar try `tcp.flags.syn==1 && tcp.flags.ack==0` — the same fan-out, now clickable. **Right-click a packet → Follow → TCP Stream** to watch one handshake in full.

### B2 · Catch a credential in the clear

This is the visceral Level-1 lesson, made real. Cleartext protocols put the password **in the packet**. Capture a login, then read it back:

```
▶ Kali 192.168.56.10  :  a cleartext HTTP login (in the sample capture)
tshark -r demo/samples/traffic.pcap -Y "http.request.method==POST" \
       -T fields -e http.request.uri -e urlencoded-form.key -e urlencoded-form.value
```

**Verified output:**

```
/login    username,password    admin,S3cr3t_on_the_wire
```

There it is — **the password, typed once, readable by anyone on the wire.** Even HTTP *Basic Auth*, which looks encoded, is just reversible base64:

```
tshark -r demo/samples/traffic.pcap -Y "http.authorization" -T fields -e http.authorization
# -> Basic YWRtaW46aHVudGVyMg==
echo "YWRtaW46aHVudGVyMg==" | base64 -d          # -> admin:hunter2
```

**Verified:** `Basic YWRtaW46aHVudGVyMg==` decodes to `admin:hunter2`. Base64 is *encoding, not encryption* — zero protection (the Level-4 crypto point, seen on the wire). On **Metasploitable `.20`** the same is true of FTP (port 21) and Telnet (23): follow the stream and the `USER`/`PASS` commands are right there. Now contrast: capture an **SSH** or **HTTPS** session and follow the stream — you get encrypted gibberish. That difference is the entire argument for encrypting management and login traffic.

---

## Part C — Chain it: Zeek turns packets into flows

Wireshark reads packets; **Zeek** reads the *whole capture* and writes one tidy line per connection — the view that scales to a real network and feeds a SIEM.

```
▶ Kali 192.168.56.10  :  run Zeek over the capture
zeek -r demo/samples/traffic.pcap             # writes conn.log, http.log, dns.log, ... in the cwd
ls *.log                                       # conn.log  http.log  ...
```

> **Don't have Zeek yet?** Install is a one-time step (see `notes.md`). Meanwhile, the exact `conn.log` it produces is already in `demo/samples/conn.log`, so you can do the rest of this part now.

Read the connection log, pulling just the columns that matter (this is what `zeek-cut` does — select fields by name):

```
# the scan stands out as a wall of S0/REJ (no service, no data) to many ports:
awk -F'\t' '!/^#/ {print $3, $6, $7, $8, $12}' demo/samples/conn.log | column -t
#            orig_h   resp_p proto service conn_state
```

**What you'll see:** the normal flows are `SF` (established, bytes both ways) on `http`/`ssh`/`ftp`/`dns`; the scan is a **run of `S0`/`REJ` with service `-`** across ports 21, 22, 23, 25, 53, … — the same scan you saw as 74 SYNs in Part A, now one obvious pattern in one column.

### C1 · Let code flag it (the automation spine)

```
python3 demo/flow_analyze.py demo/samples/conn.log
```

**Verified output:**

```
=== 23 connections, 5 fully established (SF) ===

FINDINGS:
  [SCAN] 192.168.56.10 opened no-service connections to 18 distinct ports (S0/REJ) — classic port-scan fan-out.
  [CLEARTEXT] ftp seen to 192.168.56.20:21 — credentials/data travel unencrypted; prefer the TLS/SSH variant.
  [CLEARTEXT] http seen to 192.168.56.20:80, 192.168.56.20:8000 — ...

by service:
  -         18
  http       2  cleartext
  ssh        1
  ftp        1  cleartext
  dns        1
```

It reads Zeek's `#fields` header (exactly like `zeek-cut`), counts no-service flows per source to catch the scan, and flags cleartext services. Point it at a `conn.log` from a whole `/24` and it scales — that's the jump from "I looked at packets" to "I analysed the network."

---

## Part D — Detect & fix: normal vs suspicious

![Flow shapes: normal vs scan vs beacon vs exfil](img/normal-vs-suspicious.svg)

**Reading flows like a defender.** Four shapes to recognise in `conn.log`:

- **Normal:** a few, longer-lived `SF` flows with bytes in *both* directions (a real session).
- **Scan:** many short `S0`/`REJ` flows, one source → many ports, ~no bytes (what you flagged).
- **Beacon:** the *same* small flow repeating on a fixed interval (malware calling home) — regularity is the tell.
- **Exfiltration:** one `SF` flow with a huge **outbound** byte count to an external host — the asymmetry is the tell.

**The fixes, and prove them:**

1. **Encrypt the cleartext.** Replace FTP/Telnet/HTTP with SFTP/SSH/HTTPS. Re-capture and follow the stream — the credential is now unreadable. *You've turned a readable password into metadata.*
2. **Segment.** On a flat network an attacker sniffs everyone's traffic; the host-only lab (and real VLANs/micro-segmentation, Week 15) limits what any one foothold can see.
3. **Forward Zeek's logs to the SIEM** (Week 9 → Level 3). `conn.log` is small, structured and queryable — ship it to Elastic and the "18 ports from one source" finding becomes a *standing detection*, not a one-off script run. That's the through-line: this week you read the wire by hand; in Level 3 you automate the reading.

---

## Cleanup

```bash
# nothing was changed on the targets. Housekeeping only:
rm -f *.log myscan.pcap            # Zeek logs / your live capture, if you don't need them
# keep: demo/samples/traffic.pcap + conn.log (evidence + re-usable sample)
```

**You've done it** when you can: read a scan off a capture with a display filter, follow a TCP stream, recover a cleartext credential (and explain why base64 ≠ encryption), run Zeek to get `conn.log`, and flag the scan + cleartext flows with `flow_analyze.py` — then name the fix for each and how you'd make it a standing detection.
