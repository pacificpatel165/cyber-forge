# Week 13 · Practice: six missions

> [!CAUTION]
> Use only your own isolated lab (`192.168.56.0/24`) or the sample files.

```mermaid
flowchart LR
  M1["1. Open the file<br/>5 min"]
  M2["2. Find the knocks<br/>10 min"]
  M3["3. Recover two logins<br/>10 min"]
  M4["4. Read the bill<br/>10 min"]
  M5["5. Capture your own<br/>15 min"]
  M6["6. Clear against locked<br/>10 min"]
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

## 🟩 Mission 1: Open the file (5 min)

**Goal:** Say how many packets the sample holds and which protocols.

<details><summary>💡 Hint</summary>

One tool gives facts, one gives a tree.

</details>

<details><summary>⌨️ Commands</summary>

**On Kali**

```bash
capinfos -c demo/samples/traffic.pcap
```

**On Kali**

```bash
tshark -r demo/samples/traffic.pcap -q -z io,phs
```

</details>

- [ ] **Done when:** You can name the packet count and three protocols.

## 🟦 Mission 2: Find the knocks (10 min)

**Goal:** Prove there is a scan in the file.

<details><summary>💡 Hint</summary>

Count new connection attempts, then refusals.

</details>

<details><summary>⌨️ Commands</summary>

**On Kali**

```bash
tshark -r demo/samples/traffic.pcap -Y "tcp.flags.syn==1 && tcp.flags.ack==0" | wc -l
```

**On Kali**

```bash
tshark -r demo/samples/traffic.pcap -Y "tcp.flags.reset==1" | wc -l
```

</details>

- [ ] **Done when:** You wrote one sentence that says why those two numbers mean a scan.

## 🟪 Mission 3: Recover two logins (10 min)

**Goal:** Find the form password and the Basic password.

<details><summary>💡 Hint</summary>

One is in the body, one is in a header.

</details>

<details><summary>⌨️ Commands</summary>

**On Kali**

```bash
tshark -r demo/samples/traffic.pcap -Y "http.request.method==POST" -T fields -e urlencoded-form.value
```

**On Kali**

```bash
tshark -r demo/samples/traffic.pcap -Y "http.authorization" -T fields -e http.authorization
```

</details>

- [ ] **Done when:** Both are written in your notes, with why neither was safe.

## 🟫 Mission 4: Read the bill (10 min)

**Goal:** From conn.log, name the source and count the states.

<details><summary>💡 Hint</summary>

Column 12 is the state.

</details>

<details><summary>⌨️ Commands</summary>

**On Kali**

```bash
awk -F'\t' '!/^#/ {print $12}' demo/samples/conn.log | sort | uniq -c
```

**On Kali**

```bash
python3 demo/flow_analyze.py demo/samples/conn.log
```

</details>

- [ ] **Done when:** You can explain SF, S0 and REJ.

## 🟥 Mission 5: Capture your own (15 min)

**Goal:** Record your own scan and find it again.

<details><summary>💡 Hint</summary>

Start the capture first. Use two terminals.

</details>

<details><summary>⌨️ Commands</summary>

**Kali, terminal 1**

```bash
sudo tcpdump -i eth1 -w drill.pcap
```

**Kali, terminal 2**

```bash
nmap -sT 192.168.56.20
```

**Kali, after Ctrl-C**

```bash
tshark -r drill.pcap -Y "tcp.flags.syn==1 && tcp.flags.ack==0" | wc -l
```

</details>

- [ ] **Done when:** Your count is close to the number of ports scanned.

## 🟨 Mission 6: Clear against locked (10 min)

**Goal:** Capture one SSH login and try to read it.

<details><summary>💡 Hint</summary>

Follow the stream and look.

</details>

<details><summary>⌨️ Commands</summary>

**Kali, terminal 1**

```bash
sudo tcpdump -i eth1 -w ssh.pcap tcp port 22
```

**Kali, terminal 2**

```bash
ssh msfadmin@192.168.56.20
```

**Kali**

```bash
tshark -r ssh.pcap -q -z follow,tcp,ascii,0 | head -30
```

</details>

- [ ] **Done when:** You can show what stays visible and what does not.

## 🏁 Boss level: teach it (20 min)

Draw the four layers of one packet from memory. Then explain to someone why encryption hides the words but not the call.

- [ ] Done

## My notes / blockers

-
