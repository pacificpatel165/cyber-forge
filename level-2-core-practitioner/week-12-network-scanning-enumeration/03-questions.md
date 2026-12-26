# Week 12 · Questions

> [!TIP]
> **More fun in colour:** open [`visual-lesson.html`](visual-lesson.html) in a browser. It has the same questions with instant answers and a score.

🟩 Basic  →  🟦 Medium  →  🟪 Advanced. Pick an answer first. Then open the key under that level.

## 🟩 Basic

**1. Nmap prints “3306/tcp filtered”. What came back?**

- A) A RST packet
- B) Nothing at all
- C) A SYN-ACK packet

**2. Port 23 is “closed”. What do you know for sure?**

- A) The host is off
- B) A firewall blocks it
- C) The host is up, nobody listens on 23

**3. You want only the list of live machines. Which flag?**

- A) -sn
- B) -sV
- C) -p-

**4. Plain “nmap” found nothing on port 49152. Is it closed?**

- A) Yes, it is closed
- B) Unknown: that port was not tested
- C) Yes, high ports are always closed

**5. Your tiny lab scan hangs for many seconds. Try first:**

- A) -T0
- B) -O
- C) -n

**Say it aloud**

6. Explain open, closed and filtered with doors.
7. Why run -sn before a port scan?
8. What does -sV add to a port scan?

<details><summary>🟩 Show Basic answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **B** | Silence. A firewall dropped the knock. A RST would mean closed. | 4.3 |
| 2 | **C** | Someone had to send the RST. So the host is alive. | 2.4 |
| 3 | **A** | -sn finds hosts and stops. No ports are touched. | 4.3 |
| 4 | **B** | The default scan tries only 1,000 common ports. Prove it with -p- or -p 49152. | 4.3 |
| 5 | **C** | Nmap may be waiting for a DNS server. -n skips name lookups. | 4.3 |

6. Open: someone answers. Closed: a voice says “nobody here”. Filtered: a brick wall, no sound at all.
7. To knock only on houses that exist. Scanning empty addresses wastes time.
8. A port scan says “door 80 is open”. -sV says “nginx 1.24.0 opened it”. You need the version to look up known flaws.

</details>

## 🟦 Medium

**1. You are not root. Which scan does Nmap run by default?**

- A) -sT
- B) -sS
- C) -sU

**2. -sA says “unfiltered”. Is the port open?**

- A) Yes
- B) No, it is closed
- C) You cannot tell from this

**3. A service listens on 127.0.0.1:8000. What does Kali see?**

- A) open
- B) closed
- C) filtered

**4. A UDP port shows “open|filtered”. Why?**

- A) No reply: Nmap cannot tell the two apart
- B) Half of the packets were lost
- C) The port is open and has a firewall

**5. Where did -sV find “nginx 1.24.0”?**

- A) In a list of port numbers
- B) In the HTTP Server header
- C) In the MAC address

**Say it aloud**

6. Why does root change the default scan?
7. One host has 20 open ports, another has 2. So what?
8. Port 443 is filtered, port 80 is closed. Draw the path.

<details><summary>🟦 Show Medium answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | Without root Nmap cannot build raw packets, so it asks the system to connect(). | 4.3 |
| 2 | **C** | It only proves that no firewall is in the way. Ask -sS whether it is open. | 4.3 |
| 3 | **B** | It takes local connections only, so the network side answers RST. | 4.1 |
| 4 | **A** | UDP has no handshake. Silence can mean either. Add -sV to make the service talk. | 4.3 |
| 5 | **B** | It connected, asked a web question and read the reply. curl -sI shows the same line. | 2.4 |

6. Root may build raw packets, so Nmap can send a lone SYN and walk away (-sS). A normal user must ask the system for a full connection (-sT).
7. Every open port is a possible way in. The first host has ten times the attack surface to patch, watch and defend.
8. The knock on 80 reached the host: it said RST. The knock on 443 died on the way: a firewall rule covers that port.

</details>

## 🟪 Advanced

**1. 1,001 new connections in seconds, from one address, to many ports. First check:**

- A) Is it our own approved scanner?
- B) Reboot the target
- C) Block the whole subnet

**2. You turned server_tokens off. Is the web server safe now?**

- A) Yes, nobody knows the version
- B) No, the flaw is still there: patch it
- C) Yes, if port 80 is filtered

**3. ndiff shows a new open port on a server. Nobody planned it. Next step?**

- A) Ignore it, scans vary
- B) Scan again tomorrow
- C) Find the program with ss -tlnp, then its owner

**4. NETCONF (port 830) answers a scan from the office user network. Best fix?**

- A) Move it to port 8300
- B) Allow it only from the management network
- C) Hide the banner

**5. -O says “No exact OS matches”. What do you write in the report?**

- A) OS unknown to Nmap; the SSH banner suggests Ubuntu
- B) The host has no operating system
- C) Linux, 100% sure

**Say it aloud**

6. Is hiding the version real security?
7. Design a scan alarm in one sentence. Then name its weak spot.
8. Compare the scan steps with managing a network device.

<details><summary>🟪 Show Advanced answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | It looks like a scan. Your own scanner makes the same picture, so rule that out before you act. | 4.4 |
| 2 | **B** | Hiding slows a lazy attacker. Only the patch removes the flaw. | 4.1 |
| 3 | **C** | The outside view found it. The inside view names the program and the user who runs it. | 4.3 |
| 4 | **B** | Management ports belong on their own segment. -p- finds a moved port in minutes. | 4.1 |
| 5 | **A** | Report what you measured, and the evidence for your guess. | 5.5 |

6. It is a speed bump. It slows bulk scanners, but the flaw stays. List it as “less information given away”, never as a fix.
7. Alert when one source touches more than N different ports in M seconds. Weak spots: your own scanner sets it off, and a very slow scan stays under N.
8. -sn is the discovery sweep. -sV is the NETCONF hello: the device says what it is. Scripts are the detailed get. So a management port tells a stranger a lot. Keep it on its own network.

</details>

## 🎯 Security+ (SY0-801) map

| Objective | Topic |
|---|---|
| 2.4 | Vulnerabilities and attack surfaces |
| 4.1 | Hardening and mitigating controls |
| 4.3 | Vulnerability management |
| 4.4 | Alerting and monitoring |
| 5.5 | Audits and assessments |
