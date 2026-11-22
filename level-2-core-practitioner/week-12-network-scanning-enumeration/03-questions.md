# Week 12 · Network scanning & enumeration — Questions

Answer from memory first, writing your answer under each question. Then expand the collapsible key under each level to check.

## Basic (recall + understanding)

1. Name the three port states Nmap reports and what each one means.
2. What does `-sn` do, and why would you run it before a port scan?
3. What is the difference between a port scan and `-sV`? What does `-sV` add?

<details><summary>Show Basic answers</summary>

1. **open** — a service is listening and accepted the probe. **closed** — nothing is listening, but the host actively refused (a TCP RST). **filtered** — no clear reply came back; a firewall is silently dropping the probe (which is itself a clue that something guards that port).
2. `-sn` does **host discovery only** (a "ping sweep") with no port scan — it finds which IPs on a range are alive (via ARP on a LAN, ICMP/probes across routers). You run it first to get the list of live targets before spending time scanning ports on addresses where nothing exists.
3. A plain port scan only reports **which ports are open/closed/filtered**. `-sV` adds **service and version detection**: it connects, reads the banner and probes until a signature matches, turning `80/tcp open http` into `nginx 1.24.0 (Ubuntu)`. That exact version is what you map to CVEs.

</details>

## Mid (apply + analyse — scenario based)

1. You run `nmap` (no `sudo`) and later `sudo nmap` against the same host. Nmap uses a different default scan type each time. Which, and why does privilege change it?
2. A scan of your Metasploitable target shows 20+ open ports; the Ubuntu target shows 2. In one or two sentences, what does that difference *mean* in security terms, and which Level-1 idea does it illustrate?
3. You scanned a host and port 443 comes back **filtered** while port 80 is **closed**. What does each state tell you about the network path to that host?

<details><summary>Show Mid answers</summary>

1. As a normal user, Nmap can't craft raw packets, so it uses **`-sT` (TCP connect)** — the OS completes the full three-way handshake. As root, it defaults to **`-sS` (SYN/half-open)** — it sends SYN, sees SYN-ACK, and tears down with RST before completing. `-sS` needs raw-socket privilege (root); it's faster and quieter, which is why the privileged default differs.
2. The 20+-port host has a huge **attack surface** — many reachable services, each a potential way in; the 2-port host is minimal. It's the same **attack-surface reduction** idea from Level 1 hardening (Week 10/11): every service you don't need is a door you should close. The scan makes that surface visible and measurable.
3. **closed (port 80):** the host is reachable and actively said "nothing here" (a RST came back) — so the path and host are up. **filtered (port 443):** no clear answer returned — a **firewall is dropping** the probe, so you can't tell if a service is behind it. Closed = host refuses; filtered = something in between is silently blocking.

</details>

## Advanced (design + evaluate — architect level)

1. `-sV` succeeds because services volunteer their exact version in the banner. As an architect, is hiding the version (e.g. `server_tokens off`) a real security control or theatre? Justify both sides.
2. Scanning is "loud" — a SYN scan touches many ports in seconds. Design, in words, a simple detection for scanning you could implement from the logs/telemetry you built in Level 1 (Weeks 9–11). What's the signal, and what's the false-positive risk?
3. Relate Nmap's three phases (discovery → version detection → NSE enumeration) to a protocol stack you know well (NETCONF/SNMP management plane). Where does each phase map, and what does the mapping tell you about securing a management plane?

<details><summary>Show Advanced answers</summary>

1. **Theatre-ish, but not worthless.** Hiding the version does **not** fix anything — the vulnerable code is still there, and `-sV` can often fingerprint by behaviour even without a banner. So it fails as a *control* and must never replace patching. **But** it's a cheap **friction** measure: it slows mass, banner-grabbing automation that matches "nginx 1.24.0 → CVE-X" at scale, and it reduces free reconnaissance. Verdict: a defensible defence-in-depth *speed-bump*, never a substitute for patching or firewalling. An architect lists it as "reduce information disclosure," not "mitigates CVE-X."
2. **Signal:** one source IP opening connections to **many distinct ports** (or many hosts) in a **short time window** — a fan-out that normal clients don't produce. From Week 9's forwarded logs you'd count distinct destination ports per source IP per minute and alert over a threshold; sshd's "Did not receive identification string" bursts are a corroborating signal. **False positives:** legitimate vulnerability scanners (your own OpenVAS in Week 23), monitoring/health-checks, and load balancers can look similar — so you allow-list known scanners and tune the threshold/window rather than alerting on the first few connections.
3. **Discovery (`-sn`/ARP)** ↔ finding which devices answer on the management subnet (an SNMP/ARP sweep). **Version detection (`-sV`)** ↔ the NETCONF `<hello>` capabilities exchange — the device announces exactly what it is and supports. **NSE enumeration** ↔ walking specific SNMP OIDs / issuing NETCONF `<get>` for detailed state. The mapping's lesson: a management plane *is* a high-value attack surface that readily volunteers its identity and capabilities, so it must be segmented (host-only/out-of-band), access-controlled (NACM from Week 8), and never exposed where an untrusted party can "`-sV`" it.

</details>
