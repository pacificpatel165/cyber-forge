# Week 15 · Practice: six missions

> [!CAUTION]
> Use only your own isolated lab (`192.168.56.0/24`) or the sample files.

```mermaid
flowchart LR
  M1["1. Read the race<br/>10 min"]
  M2["2. Find the word<br/>5 min"]
  M3["3. Leak it yourself<br/>15 min"]
  M4["4. Watch it cross<br/>10 min"]
  M5["5. Lock it with v3<br/>15 min"]
  M6["6. Check a signature<br/>10 min"]
  B["Boss: teach it"]
  M1 --> M2 --> M3 --> M4 --> M5 --> M6 --> B
  style M1 fill:#0f7a45,color:#fff,stroke:#0f7a45
  style M2 fill:#1363d2,color:#fff,stroke:#1363d2
  style M3 fill:#6a35c9,color:#fff,stroke:#6a35c9
  style M4 fill:#94552c,color:#fff,stroke:#94552c
  style M5 fill:#b82424,color:#fff,stroke:#b82424
  style M6 fill:#0b6f80,color:#fff,stroke:#0b6f80
  style B fill:#1b1a17,color:#ffcb2e,stroke:#ffcb2e
```

Try first. Then the hint. Then the commands.

## 🟩 Mission 1: Read the race (10 min)

**Goal:** Say which answer came first and how you know.

<details><summary>💡 Hint</summary>

Show time and address for each reply.

</details>

<details><summary>⌨️ Commands</summary>

**Week folder**

```bash
tshark -r demo/samples/dns-spoof.pcap -Y dns.flags.response==1 -T fields -e frame.time_relative -e dns.a
```

**Week folder**

```bash
python3 demo/dns_monitor.py demo/samples/dns-spoof.pcap --resolver 192.168.56.1
```

</details>

- [ ] **Done when:** You named the forged address and both times.

## 🟦 Mission 2: Find the word (5 min)

**Goal:** Find the community string in the sample.

<details><summary>💡 Hint</summary>

One field, unique values.

</details>

<details><summary>⌨️ Commands</summary>

**Week folder**

```bash
tshark -r demo/samples/snmp-public.pcap -Y snmp -T fields -e snmp.community | sort -u
```

</details>

- [ ] **Done when:** You wrote it down and why it matters.

## 🟪 Mission 3: Leak it yourself (15 min)

**Goal:** Serve SNMP on .30 and read it from Kali.

<details><summary>💡 Hint</summary>

The community line must allow Kali, not only 127.0.0.1.

</details>

<details><summary>⌨️ Commands</summary>

**Server .30**

```bash
echo 'rocommunity public 192.168.56.0/24' | sudo tee /etc/snmp/snmpd.conf
```

**Server .30**

```bash
sudo systemctl restart snmpd
```

**Kali**

```bash
snmpwalk -v2c -c public 192.168.56.30 1.3.6.1.2.1.1
```

</details>

- [ ] **Done when:** Kali shows the system branch.

## 🟫 Mission 4: Watch it cross (10 min)

**Goal:** See the word on the wire.

<details><summary>💡 Hint</summary>

Capture UDP 161 while you walk again.

</details>

<details><summary>⌨️ Commands</summary>

**Kali**

```bash
sudo timeout 10 tcpdump -i eth1 -w snmp.pcap udp port 161
```

**Kali**

```bash
tshark -r snmp.pcap -Y snmp -T fields -e snmp.community | sort -u
```

</details>

- [ ] **Done when:** Your own capture prints public.

## 🟥 Mission 5: Lock it with v3 (15 min)

**Goal:** Replace the community with a v3 user and prove both results.

<details><summary>💡 Hint</summary>

Stop snmpd before adding the user.

</details>

<details><summary>⌨️ Commands</summary>

**Server .30**

```bash
sudo systemctl stop snmpd
```

**Server .30**

```bash
echo 'createUser snmpadmin SHA "authP@ss123" AES "privP@ss123"' | sudo tee -a /var/lib/snmp/snmpd.conf
```

**Server .30**

```bash
echo 'rouser snmpadmin authPriv' | sudo tee /etc/snmp/snmpd.conf
```

**Server .30**

```bash
sudo systemctl start snmpd
```

**Kali**

```bash
snmpget -v3 -l authPriv -u snmpadmin -a SHA -A 'authP@ss123' -x AES -X 'privP@ss123' 192.168.56.30 1.3.6.1.2.1.1.5.0
```

</details>

- [ ] **Done when:** v3 answers, v2c times out.

## 🟨 Mission 6: Check a signature (10 min)

**Goal:** Look for the ad flag on a signed name.

<details><summary>💡 Hint</summary>

Needs a machine with internet access.

</details>

<details><summary>⌨️ Commands</summary>

**Any machine with internet**

```bash
dig +dnssec cloudflare.com | grep -E 'flags:|RRSIG'
```

</details>

- [ ] **Done when:** You can say what ad and RRSIG mean.

## 🏁 Boss level: teach it (20 min)

Explain why DNSSEC and DNS over TLS solve different problems. Then draw where NETCONF, SNMPv3 and the management network fit.

- [ ] Done

## My notes / blockers

-
