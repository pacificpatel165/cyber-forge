# Week 16 · Questions

> [!TIP]
> **Instant answers and a score:** open [`visual-lesson.html`](visual-lesson.html) in a browser or with VS Code **Live Preview**.

🟩 Basic → 🟦 Medium → 🟪 Advanced. Choose first, then open the key under that level.

## 🟩 Basic

**1. With several matching rules in one chain, which verdict wins?**

- A) The first matching accept or drop
- B) The last one
- C) The most recently typed

**2. Default deny means...**

- A) block everything not explicitly allowed
- B) allow all but bad sites
- C) deny only port 22

**3. A stateful firewall...**

- A) remembers connections
- B) reads only one packet at a time
- C) needs a rule for every reply

**4. Drop differs from reject because drop...**

- A) answers with a reset
- B) sends nothing back
- C) logs in all cases

**5. Which chain protects the firewall machine itself?**

- A) forward
- B) input
- C) postrouting

**Say it aloud**

6. What does a firewall decide on?
7. Stateless against stateful?
8. input, forward, output?

<details><summary>🟩 Show Basic answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | Evaluation is top to bottom and stops at a final verdict. | 4.1 |
| 2 | **A** | You list what is needed. | 4.1 |
| 3 | **A** | Replies match the tracked talk. | 4.1 |
| 4 | **B** | The sender waits and times out. | 4.1 |
| 5 | **B** | forward is for traffic passing through. | 4.1 |

6. Addresses, ports, interfaces and connection state; advanced ones also the application data.
7. Stateless judges each packet alone. Stateful remembers the conversation.
8. To this machine, through this machine, from this machine.

</details>

## 🟦 Medium

**1. A broad allow sits above a specific block. The block...**

- A) still wins
- B) is never reached
- C) runs first anyway

**2. Two hosts in one subnet attack each other. The perimeter firewall...**

- A) blocks it
- B) does not see it
- C) logs it

**3. Nmap reports 'filtered'. It means...**

- A) a service answered
- B) no answer or an administrative block
- C) the host is off for sure

**4. Why keep a management zone?**

- A) Faster links
- B) Admin ports reachable only from admin machines
- C) To save IP addresses

**5. Why allow 'established,related' first?**

- A) Replies and linked traffic pass without extra rules
- B) It blocks scans
- C) It encrypts traffic

**Say it aloud**

6. How do you find a rule that never matches?
7. Segmentation against micro-segmentation?
8. iptables against nftables?

<details><summary>🟦 Show Medium answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **B** | This is a shadowed rule. | 4.1 |
| 2 | **B** | The traffic stays on the switch. | 2.4 |
| 3 | **B** | Something on the path swallowed or refused the probe. | 4.4 |
| 4 | **B** | It shrinks who can even try. | 4.1 |
| 5 | **A** | Most packets match here and leave early. | 4.1 |

6. Read counters; a zero on a rule you expect to hit suggests an earlier rule takes the packets.
7. Zones separate groups of hosts; micro-segmentation puts policy around each host or workload.
8. nftables is the newer framework with one tool, atomic loading and sets. iptables commands now usually write nftables rules.

</details>

## 🟪 Advanced

**1. Zero trust means...**

- A) no firewalls
- B) no request is trusted only because of where it comes from
- C) only VPN users are trusted

**2. Port 443 is allowed outbound. Malware using it...**

- A) is stopped by port rules
- B) passes port rules; needs inspection, proxy or destination limits
- C) cannot use TLS

**3. Best evidence that something is probing your network?**

- A) Repeated drops from one source across many ports
- B) One reply packet
- C) A long uptime

**4. Safest way to change a remote firewall?**

- A) Flush first, then type rules
- B) Load atomically with a timed automatic undo and a console ready
- C) Disable it while editing

**5. A drop log with no rate limit can...**

- A) fill the disk or hide real events
- B) speed up filtering
- C) encrypt logs

**Say it aloud**

6. Design segmentation for a small company.
7. Why is a flat network dangerous?
8. Where does this meet your network management experience?

<details><summary>🟪 Show Advanced answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **B** | Identity and need are checked each time. | 4.1 |
| 2 | **B** | Ports do not prove what is inside. | 2.4 |
| 3 | **A** | A pattern of refusals shows scanning. | 4.8 |
| 4 | **B** | A mistake then heals itself. | 4.1 |
| 5 | **A** | Attackers can cause the noise on purpose. | 4.4 |

6. Users, servers, management, guests; default deny between them; named arrows only; host firewalls on servers; log drops.
7. One compromised host can reach everything, so one mistake becomes a full breach.
8. The management plane: device APIs such as NETCONF belong in a restricted zone with authenticated, authorised users.

</details>

## 🎯 Security+ (SY0-801) map

| Objective | Topic |
|---|---|
| 2.4 | Vulnerabilities and attack surfaces |
| 4.1 | Hardening and mitigating controls |
| 4.4 | Alerting and monitoring |
| 4.8 | Data sources for investigation |
