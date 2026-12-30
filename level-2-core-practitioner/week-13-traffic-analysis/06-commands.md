# Week 13 · Command sheet: 16 commands, decoded

> Interactive version: [`visual-lesson.html`](visual-lesson.html). Lab use only.

## 🟩 Basic

### 1 · Read a capture

**Run on Kali, in the week-13 folder**

```bash
tshark -r demo/samples/traffic.pcap | head -6
```

| Part | What it does |
|---|---|
| `tshark` | Wireshark on the command line |
| `-r` | read from a saved file, not the network |
| `head -6` | show only six lines |

<details><summary>Output</summary>

```text
    1   0.000000    127.0.0.1 → 127.0.0.1    TCP 74 56022 → 53 [SYN] Seq=0 Win=65495 Len=0 MSS=65495 SACK_PERM TSval=1671904028 TSecr=0 WS=1024
    2   0.000013    127.0.0.1 → 127.0.0.1    TCP 54 53 → 56022 [RST, ACK] Seq=1 Ack=1 Win=0 Len=0
    3   0.000036    127.0.0.1 → 127.0.0.1    TCP 74 44606 → 80 [SYN] Seq=0 Win=65495 Len=0 MSS=65495 SACK_PERM TSval=1610604089 TSecr=0 WS=1024
    4   0.000044    127.0.0.1 → 127.0.0.1    TCP 74 80 → 44606 [SYN, ACK] Seq=0 Ack=1 Win=65483 Len=0 MSS=65495 SACK_PERM TSval=3221708526 TSecr=1610604089 WS=1024
    5   0.000057    127.0.0.1 → 127.0.0.1    TCP 66 44606 → 80 [ACK] Seq=1 Ack=1 Win=65536 Len=0 TSval=1610604089 TSecr=3221708526
    6   0.000093    127.0.0.1 → 127.0.0.1    TCP 74 58970 → 23 [SYN] Seq=0 Win=65495 Len=0 MSS=65495 SACK_PERM TSval=2538373111 TSecr=0 WS=1024
```

</details>

### 2 · Count the packets

**Run on Kali, in the week-13 folder**

```bash
capinfos -c demo/samples/traffic.pcap
```

| Part | What it does |
|---|---|
| `capinfos` | facts about a capture file |
| `-c` | packet count |

<details><summary>Output</summary>

```text
File name:           demo/samples/traffic.pcap
Number of packets:   178
```

</details>

### 3 · Which protocols are inside

**Run on Kali, in the week-13 folder**

```bash
tshark -r demo/samples/traffic.pcap -q -z io,phs
```

| Part | What it does |
|---|---|
| `-q` | do not list every packet |
| `-z io,phs` | protocol hierarchy statistics: a tree of what is in the file |

<details><summary>Output</summary>

```text

===================================================================
Protocol Hierarchy Statistics
Filter: 

eth                                      frames:178 bytes:14213
  ip                                     frames:178 bytes:14213
    tcp                                  frames:178 bytes:14213
      http                               frames:6 bytes:2858
        data-text-lines                  frames:3 bytes:2279
          tcp.segments                   frames:1 bytes:423
        urlencoded-form                  frames:1 bytes:260
===================================================================
```

</details>

### 4 · Who talked to whom

**Run on Kali, in the week-13 folder**

```bash
tshark -r demo/samples/traffic.pcap -q -z conv,tcp | head -12
```

| Part | What it does |
|---|---|
| `-z conv,tcp` | one line per TCP conversation, with bytes each way |

<details><summary>Output</summary>

```text
================================================================================
TCP Conversations
Filter:<No Filter>
                                                           |       <-      | |       ->      | |     Total     |    Relative    |   Duration   |
                                                           | Frames  Bytes | | Frames  Bytes | | Frames  Bytes |      Start     |              |
127.0.0.1:53570            <-> 127.0.0.1:8000                   6 960 bytes       6 598 bytes      12 1558 bytes     0.021202000         0.0088
127.0.0.1:44616            <-> 127.0.0.1:80                     4 1134 bytes       6 476 bytes      10 1610 bytes     0.012775000         0.0025
127.0.0.1:44628            <-> 127.0.0.1:80                     4 1134 bytes       6 519 bytes      10 1653 bytes     0.036361000         0.0006
127.0.0.1:44606            <-> 127.0.0.1:80                     1 74 bytes        3 206 bytes       4 280 bytes     0.000036000         0.0003
127.0.0.1:41212            <-> 127.0.0.1:22                     1 74 bytes        3 206 bytes       4 280 bytes     0.000112000         0.0003
127.0.0.1:56022            <-> 127.0.0.1:53                     1 54 bytes        1 74 bytes        2 128 bytes     0.000000000         0.0000
127.0.0.1:58970            <-> 127.0.0.1:23                     1 54 bytes        1 74 bytes        2 128 bytes     0.000093000         0.0000
```

</details>

### 5 · Count the knocks (lone SYNs)

**Run on Kali, in the week-13 folder**

```bash
tshark -r demo/samples/traffic.pcap -Y "tcp.flags.syn==1 && tcp.flags.ack==0" | wc -l
```

| Part | What it does |
|---|---|
| `-Y` | display filter: what to show |
| `syn==1 && ack==0` | a new connection attempt, not a reply |
| `wc -l` | count lines |

<details><summary>Output</summary>

```text
74
```

</details>

### 6 · Count the slammed doors (RST)

**Run on Kali, in the week-13 folder**

```bash
tshark -r demo/samples/traffic.pcap -Y "tcp.flags.reset==1" | wc -l
```

| Part | What it does |
|---|---|
| `tcp.flags.reset==1` | packets that refuse or cut a connection |

<details><summary>Output</summary>

```text
71
```

</details>

### 7 · Capture live traffic

**Run on Kali, your own lab only**

```bash
sudo tcpdump -i eth1 -w myscan.pcap
```

| Part | What it does |
|---|---|
| `sudo` | capturing needs root |
| `-i eth1` | the interface (card) to listen on |
| `-w` | write raw packets to a file; stop with Ctrl-C |

## 🟦 Medium

### 8 · List web requests

**Run on Kali, in the week-13 folder**

```bash
tshark -r demo/samples/traffic.pcap -Y "http.request" -T fields -e ip.src -e ip.dst -e http.request.method -e http.request.uri
```

| Part | What it does |
|---|---|
| `-T fields` | print only chosen fields |
| `-e` | one field to print (repeat it) |

<details><summary>Output</summary>

```text
127.0.0.1	127.0.0.1	GET	/
127.0.0.1	127.0.0.1	POST	/login
127.0.0.1	127.0.0.1	GET	/
```

</details>

### 9 · Pull the form login

**Run on Kali, in the week-13 folder**

```bash
tshark -r demo/samples/traffic.pcap -Y "http.request.method==POST" -T fields -e http.request.uri -e urlencoded-form.key -e urlencoded-form.value
```

| Part | What it does |
|---|---|
| `method==POST` | requests that send data |
| `urlencoded-form.key` | the form field names |
| `urlencoded-form.value` | what was typed |

<details><summary>Output</summary>

```text
/login	username,password	admin,S3cr3t_on_the_wire
```

</details>

### 10 · Find Basic authentication

**Run on Kali, in the week-13 folder**

```bash
tshark -r demo/samples/traffic.pcap -Y "http.authorization" -T fields -e http.authorization
```

| Part | What it does |
|---|---|
| `http.authorization` | the header that carries the login |

<details><summary>Output</summary>

```text
Basic YWRtaW46aHVudGVyMg==
```

</details>

### 11 · Decode it

**Run on Kali, in the week-13 folder**

```bash
echo "YWRtaW46aHVudGVyMg==" | base64 -d
```

| Part | What it does |
|---|---|
| `base64 -d` | decode: reverses the spelling, no key |

<details><summary>Output</summary>

```text
admin:hunter2
```

</details>

### 12 · Follow one conversation

**Run on Kali, in the week-13 folder**

```bash
tshark -r demo/samples/traffic.pcap -q -z follow,tcp,ascii,72 | head -18
```

| Part | What it does |
|---|---|
| `-z follow,tcp,ascii` | rebuild one conversation as text |
| `72` | the stream number (find it with -e tcp.stream) |

<details><summary>Output</summary>

```text

===================================================================
Follow: tcp,ascii
Filter: tcp.stream eq 72
Node 0: 127.0.0.1:53570
Node 1: 127.0.0.1:8000
194
POST /login HTTP/1.1
Host: 127.0.0.1:8000
User-Agent: curl/8.5.0
Accept: */*
Content-Length: 42
Content-Type: application/x-www-form-urlencoded

username=admin&password=S3cr3t_on_the_wire
	199
HTTP/1.0 501 Unsupported method ('POST')
Server: SimpleHTTP/0.6 Python/3.13.17
```

</details>

### 13 · Make flow logs with Zeek

**Run on Kali, after installing Zeek**

```bash
zeek -r demo/samples/traffic.pcap
```

| Part | What it does |
|---|---|
| `zeek -r` | read a capture and write conn.log, http.log and more in this folder |

> [!NOTE]
> Not run when this lesson was built (Zeek was not installed). The repo already ships demo/samples/conn.log.

## 🟪 Advanced

### 14 · Read the flow log

**Run on Kali, in the week-13 folder**

```bash
awk -F'\t' '!/^#/ {print $3, $5, $6, $8, $12}' demo/samples/conn.log | head -8
```

| Part | What it does |
|---|---|
| `-F'\t'` | columns are split by tabs |
| `!/^#/` | skip header lines |
| `$3 $5 $6` | source address, destination address, destination port |
| `$8 $12` | service, connection state |

<details><summary>Output</summary>

```text
192.168.56.10 192.168.56.20 21 - S0
192.168.56.10 192.168.56.20 22 - S0
192.168.56.10 192.168.56.20 23 - S0
192.168.56.10 192.168.56.20 25 - S0
192.168.56.10 192.168.56.20 53 - S0
192.168.56.10 192.168.56.20 80 - S0
192.168.56.10 192.168.56.20 110 - REJ
192.168.56.10 192.168.56.20 111 - S0
```

</details>

### 15 · Count states

**Run on Kali, in the week-13 folder**

```bash
awk -F'\t' '!/^#/ {print $12}' demo/samples/conn.log | sort | uniq -c
```

| Part | What it does |
|---|---|
| `$12` | the conn_state column |
| `sort \| uniq -c` | count each different value |

<details><summary>Output</summary>

```text
      5 REJ
     13 S0
      5 SF
```

</details>

### 16 · Let code flag it

**Run on Kali, in the week-13 folder**

```bash
python3 demo/flow_analyze.py demo/samples/conn.log
```

| Part | What it does |
|---|---|
| `flow_analyze.py` | reads the #fields header, then flags scans and cleartext services |

<details><summary>Output</summary>

```text
=== 23 connections, 5 fully established (SF) ===

FINDINGS:
  [SCAN] 192.168.56.10 opened no-service connections to 18 distinct ports (S0/REJ) — classic port-scan fan-out.
  [CLEARTEXT] ftp seen to 192.168.56.20:21 — credentials/data travel unencrypted; prefer the TLS/SSH variant.
  [CLEARTEXT] http seen to 192.168.56.20:80, 192.168.56.20:8000 — credentials/data travel unencrypted; prefer the TLS/SSH variant.

by service:
  -         18  
  http       2  cleartext
  ssh        1  
  ftp        1  cleartext
  dns        1
```

</details>

---

Command outputs were produced from the repo's sample files. traffic.pcap was recorded on one machine (127.0.0.1). conn.log uses lab addresses (192.168.56.x) and is a separate sample, not made from that capture. Scan and login figures therefore differ between the two files.
