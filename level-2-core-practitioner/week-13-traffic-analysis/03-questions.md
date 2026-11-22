# Week 13 · Traffic analysis — Questions

Answer from memory first, writing under each question. Then expand the key under each level.

## Basic (recall + understanding)

1. What's the difference between a **capture filter** and a **display filter**? Give one example of each.
2. In one line each: what job does **Wireshark** do best, and what job does **Zeek** do best?
3. Why can you read a password from an **FTP** session in Wireshark but not from an **SSH** session?

<details><summary>Show Basic answers</summary>

1. A **capture filter** (BPF syntax, e.g. `tcp port 80`) decides what gets *written to the pcap* — it's applied before capture and can't be changed afterward, so anything it excludes is lost. A **display filter** (Wireshark syntax, e.g. `http.request.method == "POST"`) decides what you *see* in an already-captured file — applied after capture and changeable freely. Rule: capture broad, filter narrow on display.
2. **Wireshark** = the microscope: full decode of a single packet or one reassembled stream — best for "what exactly happened here?" **Zeek** = the satellite: one structured log line per connection across all traffic — best for "what's happening network-wide, and what's abnormal?"
3. FTP is a **cleartext** protocol — the `USER`/`PASS` commands travel as readable bytes, so Wireshark shows them directly. SSH is **encrypted** — you see the connection's metadata (who, when, how many bytes) but the payload is ciphertext, so the password isn't recoverable from the capture.

</details>

## Mid (apply + analyse — scenario based)

1. You open `conn.log` and see 60 lines from `192.168.56.10`, almost all `conn_state` = `S0` or `REJ`, service `-`, to 60 different destination ports, each ~0 bytes. What happened, and which single column told you?
2. A colleague says "we use HTTP Basic Auth, so the password is encoded and safe in transit." Correct them precisely, with the mechanism.
3. You must investigate a suspected intrusion but only have 10 GB of full packet capture and 20 minutes. Do you start in Wireshark or Zeek, and why? What do you do first?

<details><summary>Show Mid answers</summary>

1. A **port scan**: one source opening connections to many ports that returned no service and no data. The **`conn_state` column** told you — a wall of `S0` (SYN sent, no reply) and `REJ` (rejected with RST) is the scan fan-out signature; `SF` would be normal established sessions. (Distinct destination ports from one source is the corroborating count.)
2. HTTP Basic Auth sends `Authorization: Basic <base64(user:pass)>`. **Base64 is encoding, not encryption** — it's fully reversible with no key (`base64 -d`), so anyone on the wire reads the credential instantly (e.g. `YWRtaW46aHVudGVyMg==` → `admin:hunter2`). It is zero protection in transit; only **TLS/HTTPS** (which encrypts the whole request, header included) makes it safe.
3. **Start in Zeek.** 10 GB is far too much to eyeball in Wireshark; run `zeek -r` to get `conn.log`/`http.log`/`dns.log`, then triage the *flows* — unusual destinations, scan patterns, long/large transfers, rare services. Zeek narrows 10 GB to a handful of suspicious connections; *then* you pull those specific streams into Wireshark for packet-level detail. Satellite to find, microscope to confirm.

</details>

## Advanced (design + evaluate — architect level)

1. TLS hides payload but not metadata. As an architect building detections, what can you still learn from **encrypted** traffic, and what does that imply for both defenders and privacy?
2. You want "a scan of our network" to become a standing alert, not a one-off script. Design the pipeline from packets to alert using the tools across Weeks 9–13, and name the main false-positive source and how you'd tame it.
3. Full packet capture is the highest-fidelity evidence but the most expensive to store; Zeek logs are cheap but lossy. Frame the trade-off and propose a retention design for a mid-size network.

<details><summary>Show Advanced answers</summary>

1. From encrypted flows you still see: **endpoints and timing** (who talked to whom, when), **volume and direction** (bytes each way — exfil shows as large outbound), **cadence** (regular intervals = beaconing), the **SNI / certificate** (often the destination hostname), and **JA3/JA4-style TLS fingerprints** of the client. So you can detect scanning, beaconing, exfil-by-volume and odd destinations *without decrypting*. The implication: metadata alone is powerful for defence — and, the same fact, revealing for privacy, which is why metadata is sensitive even when content is encrypted.
2. **Pipeline:** Zeek on a SPAN/tap writes `conn.log` → ship it (Week 9 forwarding) to the Elastic SIEM (Level 3) → a detection rule counts *distinct destination ports (or hosts) per source IP per time window* and alerts over a threshold → the alert carries the source, count and window. **Main false positive:** your *own* authorised scanners (OpenVAS in Week 23), vulnerability tooling, monitoring health-checks and load balancers all fan out similarly. **Tame it** with an allow-list of known scanner IPs, tuned thresholds/time-windows, and business-hours/asset context — alert on *unexpected* fan-out, not all of it.
3. **Trade-off:** full pcap answers "exactly what bytes crossed?" but is huge (hours of a busy link = TB) and short-lived; Zeek logs answer "which connections happened?" at ~1/1000 the size but can't reconstruct payloads. **Design:** keep **Zeek logs long** (months, in the SIEM — they're cheap and queryable) as the always-on record; keep **full pcap short** (a rolling 24–72 h buffer, or triggered capture on an alert) for deep-dive on recent events. Investigations start in the long Zeek history to find *when/what*, then pull pcap if it's still in the buffer — and critical captures are exported and retained per policy. Cheap-and-lossy for breadth, expensive-and-complete for the recent window.

</details>
