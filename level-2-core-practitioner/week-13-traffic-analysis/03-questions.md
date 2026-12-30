# Week 13 · Questions

> [!TIP]
> **Instant answers and a score:** open [`visual-lesson.html`](visual-lesson.html) in a browser or with VS Code **Live Preview**.

🟩 Basic → 🟦 Medium → 🟪 Advanced. Choose first, then open the key under that level.

## 🟩 Basic

**1. Which tool gives one summary line per connection?**

- A) Wireshark
- B) Zeek
- C) ping

**2. You want to see the exact words of one HTTP request. Which view?**

- A) The flow log
- B) The packet view
- C) The routing table

**3. Base64 in a login header is...**

- A) encryption
- B) encoding that anyone can reverse
- C) a one-way hash

**4. A capture filter decides...**

- A) what is written to the file
- B) what colour packets are
- C) which tool runs

**5. Over SSH, a watcher can still see...**

- A) the password
- B) who connected and when
- C) the typed commands

**Say it aloud**

6. Explain Wireshark and Zeek with the phone analogy.
7. Name the layers of a web request, outside to inside.
8. Why is FTP risky?

<details><summary>🟩 Show Basic answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **B** | Zeek writes conn.log: one line per flow. | 4.8 |
| 2 | **B** | Wireshark or tshark decode every layer and can follow a stream. | 4.8 |
| 3 | **B** | No key is needed to decode it. | 2.4 |
| 4 | **A** | It acts before saving. What it drops is gone. | 4.4 |
| 5 | **B** | Metadata stays visible. | 4.1 |

6. Wireshark records the call. Zeek writes the bill. The call shows what was said. The bill shows patterns across thousands of calls.
7. Ethernet, IP, TCP, HTTP.
8. It sends the user name and password as readable text.

</details>

## 🟦 Medium

**1. Zeek state S0 means...**

- A) a normal session
- B) a SYN with no reply
- C) a finished download

**2. Zeek state REJ means...**

- A) rejected with a reset
- B) encrypted
- C) retried

**3. You want to change the filter after capturing. Use a...**

- A) capture filter
- B) display filter
- C) new capture

**4. Why can a switch make sniffing harder?**

- A) It encrypts frames
- B) It sends each frame only to its port
- C) It blocks Wireshark

**5. 74 lone SYNs and 71 resets from one host in under a second suggest...**

- A) a port scan
- B) a video call
- C) a backup

**Say it aloud**

6. Capture filter against display filter?
7. What makes a scan visible in conn.log?
8. Where would you put a sensor?

<details><summary>🟦 Show Medium answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **B** | A knock that nobody answered. | 4.4 |
| 2 | **A** | The port was closed and said so. | 4.4 |
| 3 | **B** | Display filters only change the view. | 4.8 |
| 4 | **B** | You need a mirror (SPAN) port or a TAP to get a copy. | 4.4 |
| 5 | **A** | Many knocks, many refusals, one source. | 4.4 |

6. The capture filter chooses what is saved. The display filter chooses what is shown. Save broadly, filter narrowly.
7. One source, many destination ports, no service, states S0 or REJ.
8. Where the traffic you care about passes: a mirror port at the gateway or server segment.

</details>

## 🟪 Advanced

**1. The same small flow repeats every 60 seconds to one outside address. Think of...**

- A) a beacon from malware
- B) a port scan
- C) DNS caching

**2. One flow sends 4 GB outward to an unknown host at night. First step?**

- A) Delete the log
- B) Check whether it is a known backup or transfer
- C) Reboot the switch

**3. Why is wire evidence valuable after a host is taken over?**

- A) The attacker cannot edit packets already recorded elsewhere
- B) Packets are always encrypted
- C) It needs no storage

**4. Full packet capture for a month is too large. A sensible design is...**

- A) keep nothing
- B) keep flow logs long and packets for a short window
- C) keep only DNS

**5. HTTPS hides the page. What can still help detection?**

- A) Destination, size, timing and server name
- B) The password
- C) Nothing at all

**Say it aloud**

6. Design a scan alert and name its blind spot.
7. What does encryption change for a defender?
8. How is conn.log like your network management telemetry?

<details><summary>🟪 Show Advanced answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | Regular timing is the clue. Check it before you conclude: updaters do this too. | 4.4 |
| 2 | **B** | It may be data theft or a scheduled job. Confirm before acting. | 4.8 |
| 3 | **A** | A separate sensor keeps its own copy. | 4.8 |
| 4 | **B** | Small summaries for history, detail for recent events. | 4.4 |
| 5 | **A** | Behaviour is visible even when content is not. | 4.4 |

6. Alert when one source touches more than N ports in M seconds. A very slow scan stays under the limit.
7. Content inspection fades. Flow shape, names, certificates and endpoint logs matter more.
8. Both keep a summary per session so you can trend and alert without keeping every packet.

</details>

## 🎯 Security+ (SY0-801) map

| Objective | Topic |
|---|---|
| 2.4 | Vulnerabilities and attack surfaces |
| 4.1 | Hardening and mitigating controls |
| 4.4 | Alerting and monitoring |
| 4.8 | Data sources for investigation |
