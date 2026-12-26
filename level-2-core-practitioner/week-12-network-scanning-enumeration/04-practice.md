# Week 12 · Practice: six missions

> [!CAUTION]
> Scan only your own lab, `192.168.56.0/24`.

> [!TIP]
> The same missions, with tick boxes that remember you, are in [`visual-lesson.html`](visual-lesson.html).

```mermaid
flowchart LR
  M1["1. Find the houses<br/>5 min"]
  M2["2. Count the doors<br/>10 min"]
  M3["3. Ask who is there<br/>10 min"]
  M4["4. One sharp question<br/>5 min"]
  M5["5. Close a door<br/>15 min"]
  M6["6. Catch yourself<br/>10 min"]
  B["Boss: teach it<br/>20 min"]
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

## 🟩 Mission 1: Find the houses (5 min)

**Goal:** List every machine that is awake in your lab.

<details><summary>💡 Hint</summary>

You want hosts, not ports.

</details>

<details><summary>⌨️ Commands</summary>

**Kali `.10`**

```bash
sudo nmap -n -sn 192.168.56.0/24
```

</details>

- [ ] **Done when:** You can point at .10, .20 and .30.

## 🟦 Mission 2: Count the doors (10 min)

**Goal:** Compare Metasploitable (.20) with Ubuntu (.30). Which has more open doors?

<details><summary>💡 Hint</summary>

The default scan is enough. Save both results.

</details>

<details><summary>⌨️ Commands</summary>

**Kali `.10`**

```bash
sudo nmap -n -oA doors20 192.168.56.20
```

**Kali `.10`**

```bash
sudo nmap -n -oA doors30 192.168.56.30
```

</details>

- [ ] **Done when:** You have two numbers, and one sentence on what the difference means.

## 🟪 Mission 3: Ask who is there (10 min)

**Goal:** Write down the exact version of three services on .20.

<details><summary>💡 Hint</summary>

One flag reads the banners. It can take a few minutes on .20.

</details>

<details><summary>⌨️ Commands</summary>

**Kali `.10`**

```bash
sudo nmap -n -sV -oA who20 192.168.56.20
```

**Kali `.10`**

```bash
python3 demo/parse_nmap.py who20.xml --csv who20.csv
```

</details>

- [ ] **Done when:** Three products with version numbers are in your notes.

## 🟫 Mission 4: One sharp question (5 min)

**Goal:** Does .20 let a stranger log in to FTP?

<details><summary>💡 Hint</summary>

There is a script for exactly this. Read its help first.

</details>

<details><summary>⌨️ Commands</summary>

**Kali `.10`**

```bash
nmap --script-help ftp-anon
```

**Kali `.10`**

```bash
sudo nmap -n --script ftp-anon -p 21 192.168.56.20
```

</details>

- [ ] **Done when:** You can say yes or no, and show the line that proves it.

## 🟥 Mission 5: Close a door (15 min)

**Goal:** Open a test web server on .30, find it, close it to the network, prove it.

<details><summary>💡 Hint</summary>

Change the bind address. Then compare the two saved scans.

</details>

<details><summary>⌨️ Commands</summary>

**Target `.30`**

```bash
python3 -m http.server 8000
```

**Kali `.10`**

```bash
sudo nmap -n -p 8000 -oA m5a 192.168.56.30
```

**Target `.30`**

```bash
python3 -m http.server 8000 --bind 127.0.0.1     # press Ctrl-C first
```

**Kali `.10`**

```bash
sudo nmap -n -p 8000 -oA m5b 192.168.56.30
```

**Kali `.10`**

```bash
ndiff m5a.xml m5b.xml
```

</details>

- [ ] **Done when:** ndiff shows minus open, plus closed.

## 🟨 Mission 6: Catch yourself (10 min)

**Goal:** See your own scan from the target's side.

<details><summary>💡 Hint</summary>

Start the counter on .30 first. You have 10 seconds. Check your card's name with ip a.

</details>

<details><summary>⌨️ Commands</summary>

**Target `.30`**

```bash
sudo timeout 10 tcpdump -lnni enp0s8 'tcp[tcpflags] == tcp-syn' | cut -d' ' -f3 | cut -d. -f1-4 | grep . | sort | uniq -c
```

**Kali `.10`**

```bash
sudo nmap -n 192.168.56.30
```

</details>

- [ ] **Done when:** One line shows about 1,000 packets from 192.168.56.10.

## 🏁 Boss level: teach it (20 min)

Close this page. Do missions 1 to 3 from memory. Then explain open, closed and filtered to someone in one minute.

- [ ] I did missions 1 to 3 without notes
- [ ] I explained the three port states to someone

## Extra, when you have time

- [ ] TryHackMe room [Nmap](https://tryhackme.com/room/furthernmap): guided practice on their own targets. Check whether your account includes it.
- [ ] Hack The Box Starting Point: the same steps on a new machine. Better after Level 3 starts.

## My notes / blockers

-
