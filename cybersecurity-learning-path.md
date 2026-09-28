# Prashant's Cybersecurity Learning Path

_Master plan · v2 · updated 28 Sep 2026 · @Prashant Patel_

> **v2 changelog (28 Sep 2026).** Four market-driven changes, in response to current hiring signals (agentic/cloud-native security demand; a wave of AI-security certs):
> 1. **Automation is now a visible spine** running through every level — parallel to the AI/ML spine. Networking + security you already have; automation is the multiplier that separates you from tool-only engineers.
> 2. **Agentic SOC / detection-as-code** added hands-on in Level 3 (LLM triages Elastic alerts → enriches → proposes detections). Your strongest differentiator: Elasticsearch + Python + AI in one person.
> 3. **eBPF / Cilium / Tetragon** and **Terraform / IaC security** (tfsec, Checkov, OPA) added into Level 4, where the cluster and cloud lab already live.
> 4. **Cert guide updated**: CompTIA **SecAI+** added as an optional AI-security checkpoint after Security+ (its domains map ~1:1 onto your AI spine); **ISC2 AI cert** flagged as watch-and-decide (in development, pilot before year-end); **AutoOps+** noted and skipped (AIOps, not security).
> Sources: CompTIA SecAI+; Network World (SecAI+, AutoOps+, ISC2 AI cert); Help Net Security jobs roundup.

## How this course works
This is an 18-month, 78-week path from security foundations to architect level at about 6 hours a week. Every lab runs on your own Linux lab. Certifications sit at the end of each level as a checkpoint, not as the goal.

**The learning loop.** Every topic follows the same cycle: understand it → see it on the wire or in the logs → break it in the lab → fix it → detect it → write it up. You learn the attack so you can design the defence.

**Five levels, basic to excellent.**
1. **Level 1: Foundations (Weeks 1–10).** Lab build, Kali and Linux through a security lens, crypto and identity, attacker methodology.
2. **Level 2: Core practitioner (Weeks 11–24).** Network attacks and defences, web and API security, vulnerability management, then Security+.
3. **Level 3: Offence and defence in depth (Weeks 25–40).** Linux and Windows privilege escalation, Active Directory, detection engineering with Elastic, **detection-as-code and an agentic-SOC build**, incident response and forensics.
4. **Level 4: Cloud-native and cloud (Weeks 41–62).** Container hardening, Kubernetes security **(incl. eBPF/Cilium/Tetragon)**, AWS security, **Terraform/IaC security**, supply chain, then CKA → CKS.
5. **Level 5: Architect (Weeks 63–78).** Threat modelling, zero-trust architecture, AI/LLM security, a capstone project, then CISSP preparation.

### Weekly rhythm (about 6 hours)
One topic per week, one lesson per day, sent each morning by your daily task.

| Day | Lesson | Time |
| --- | --- | --- |
| Mon | Theory: only what you need, with a networking analogy | 45 min |
| Tue | Basic lab: see it happen (commands, packet capture, logs) | 45 min |
| Wed | Intermediate lab: do it yourself with less guidance | 60 min |
| Thu | Advanced lab: chain it, automate it, or attack a harder target | 60–75 min |
| Fri | Detect and fix: harden the system, write the detection rule, prove the fix | 45 min |
| Sat | Exam-style questions + a one-page write-up for your GitHub | 60 min |
| Sun | Rest or catch-up | — |

**Rules of engagement.** You only attack machines you own or platforms that give you permission (TryHackMe, Hack The Box, deliberately vulnerable apps in your lab). Never scan or attack your employer's network, your ISP, or any public IP.

## Your starting point and target role
You start ahead on networking, Linux and systems design and behind on security tooling, Windows/AD, Kubernetes, AWS and automation. The plan skips what you know and spends the time on the gaps.

| Area | Where you are | What the course does |
| --- | --- | --- |
| Networking, protocols, NETCONF/RESTCONF/SNMP | Expert | Skip the basics; reuse it as the lens for every attack and defence |
| Linux, Docker, C/C++, Python, GDB | Strong hands-on | Short security refresh, then straight to privilege escalation, hardening, container escapes |
| Elasticsearch | Production experience | Becomes your SIEM in Level 3 (Elastic Security) and the data plane for your agentic-SOC build |
| Architecture, product ownership | Senior | Level 5 turns this into security architecture, threat modelling and CISSP |
| Security tooling (Kali, Burp, Nmap scripting, Metasploit) | Newer | Learned gradually from Week 3 |
| Windows and Active Directory | Gap | Full block in Level 3, as most breaches pivot through AD |
| Kubernetes | Theory only | Hands-on on a local cluster, incl. eBPF/Cilium, ending with CKA and CKS |
| AWS | Very little | Free-tier account plus free labs in Level 4 |
| Automation (SOAR, IaC/Terraform, detection-as-code, agentic) | Gap | New **automation spine** through every level; hands-on in Levels 3–5 |

**Target roles (in order of fit).** Security Engineer / Security Architect for network and cloud platforms → Cloud and Kubernetes Security Engineer → Detection Engineer → **AI Security Engineer**. Pentesting is learned for understanding, not as the main career track.

**What is deliberately trimmed.** Deep binary exploitation and malware reverse engineering get one awareness week each, not full modules. They take hundreds of hours and lead to researcher roles, not architect roles. Add them later as a specialisation.

## Lab and platform stack
Your existing WSL + Docker setup covers most of Levels 1–2. Add a VirtualBox lab for Windows in Level 3, a local Kubernetes cluster and an AWS free-tier account in Level 4.

| Component | Used for | When | Cost |
| --- | --- | --- | --- |
| Ubuntu on WSL2 + Docker | Target services, hardening, scripting, your own vulnerable apps | Week 1 onward | Free |
| Kali Linux (WSL or VirtualBox VM) | Standard security toolkit: Nmap, Wireshark, Burp Suite Community, and more | Week 1 onward | Free |
| VirtualBox, isolated host-only network | Windows Server + Windows client lab for Active Directory | Level 3 | Free (Windows evaluation ISOs) |
| Elastic Stack (Docker) | SIEM: collect logs, write detections, investigate; feed the agentic-SOC build | Level 3 onward | Free |
| kind or k3d cluster | Kubernetes security labs and CKA/CKS practice | Level 4 | Free |
| Cilium / Hubble / Tetragon (on the cluster) | eBPF network policy, runtime security, flow observability | Level 4 | Free |
| Terraform + tfsec/Checkov/OPA | IaC provisioning and policy-as-code scanning | Level 4 | Free |
| AWS account | IAM, CloudTrail, GuardDuty, KMS labs | Level 4 | New accounts get credits for 6 months |
| LLM API or local model + LangGraph/CrewAI | Agentic-SOC build (alert triage, enrichment, detection-as-code) | Level 3 onward | Free tier / local |
| TryHackMe | Guided rooms matching each week's topic | Throughout | Free tier; optional paid |
| Hack The Box | Harder practice machines | Level 3 onward | Free tier; optional paid |
| OWASP Juice Shop / crAPI | Legal web and API practice targets | Level 2 | Free |
| flaws.cloud / flaws2.cloud | Free AWS misconfiguration labs | Level 4 | Free |

**Hardware.** 16 GB RAM handles Levels 1–2 and Level 4. The Windows AD lab in Level 3 needs 3 VMs; 32 GB is comfortable, 16 GB works if you run 2 at a time.

**Safety habits from Day 1.** Keep lab VMs on a host-only network. Take snapshots before each lab. Set an AWS billing alarm on the first day you create the account.

## Certification guide
Recommended core sequence: **Security+ (Week 24) → CKA (Week 54) → CKS (Week 62) → CISSP (Week 78+)**. AI-security certs are optional add-ons, timed to when they are generally available and recognised.

| Cert | What it proves | Status / exam style | Cost (Sep 2026) | Fit for you |
| --- | --- | --- | --- | --- |
| CompTIA Security+ | Broad security foundations | 90 min, MC + simulations | $439 | Core. HR baseline |
| CKA | You can run Kubernetes | 2 hrs, hands-on CLI | $445, 2 attempts | Core. Required for CKS |
| CKS | You can secure Kubernetes | 2 hrs, hands-on CLI | $445, 2 attempts | Core. Best engineering proof |
| CISSP | Security architecture and governance | 3 hrs, adaptive MC | $749 | Core, year 2. Needs 5 yrs exp (degree counts as 1) |
| **CompTIA SecAI+** (v2 add) | You can secure AI systems and use AI in the SOC | Available now (launched Feb 2026); 60 q, 60 min, MC + performance | ~$400 (confirm at booking) | **Optional, on-target.** Domains map to your AI spine: securing AI systems (40%), AI-assisted security (24%), AI GRC (19%), AI basics (17%). Prereq: Security+. Slot after Security+ or as the Level 5 AI checkpoint. New cert — differentiator, not a gate |
| **ISC2 AI security cert** (v2 add) | AI security (prompt injection, data poisoning), vendor-neutral | In development; pilot expected before year-end 2026 | TBA | **Watch and decide.** Likely governance/architecture-flavoured — fits the CISSP/architect endgame. Commit once GA and recognised |
| **CompTIA AutoOps+** (v2 note) | AIOps / automation operations | Launched Jun 2026 (AT0-001) | ~$430 | **Skip** for this path — automation *ops*, not security. Only if you drift toward platform/SRE-security |
| AWS Security Specialty | You can secure AWS | 170 min, 65 q | $300 | Optional, if cloud roles attract you |
| CySA+ | Security analyst / blue team | 165 min, MC + simulations | ~$425–439 | Optional, if you choose detection engineering |
| CCSP | Cloud security architecture | MC | $599 | Optional, after CISSP |
| HTB CPTS | Hands-on pentesting | Multi-day practical + report | ~$210 exam + subscription | Optional, cheaper than OSCP |
| OSCP | Professional pentesting | 24-hr practical + report | $1,749 | Skip unless you choose offensive security |
| CEH v13 | Survey of hacking concepts | 4 hrs, 125 MC | ~$950–1,199 | Skip; Security+ meets the same HR need |

**Security+ version timing.** SY0-801 is expected around 17 Nov 2026 and adds AI/LLM security; SY0-701 likely retires around May 2027. You sit the exam around April 2027, so decide the version in February. Note: SY0-801's AI content already front-runs much of SecAI+, so don't double-pay for overlapping material — let Security+ carry the baseline and use SecAI+ only for the credential.

**Saving money.** Linux Foundation runs frequent 30–50% sales on CKA/CKS. CompTIA bundles with a retake cost about $100 more than a single voucher.

## Roadmap overview
Starting Monday 5 October 2026, the path runs to about April 2028: Security+ around April 2027, CKA and CKS in late 2027, CISSP preparation in early 2028. Each level ends at a checkpoint; you move on only when the checkpoint is done, so a slow week shifts the dates instead of skipping content.

## Curriculum: Levels 1 and 2

### Level 1: Foundations (Weeks 1–10)

| Wk | Topic | Key hands-on (Linux/Kali) |
| --- | --- | --- |
| 1 | Build and isolate the lab | Kali + Ubuntu, host-only/isolated network, snapshots, tcpdump sanity check |
| 2 | Threat modelling and the attacker mindset | Map your NetMind design with STRIDE; draw its trust boundaries |
| 3 | Linux security internals | Users, groups, SUID/SGID, capabilities via getcap; audit a process with /proc, lsof, strace |
| 4 | Cryptography that matters | OpenSSL: symmetric vs asymmetric, hashing, TLS handshake in Wireshark |
| 5 | PKI, certificates and TLS | Build a mini CA; inspect and forge-test certs; compare with your NETCONF-over-TLS experience |
| 6 | Authentication and identity | Password hashing, MFA, OAuth2/OIDC and JWT structure; crack a weak hash with john |
| 7 | Access control models | RBAC vs ABAC; apply least privilege to a service; tie to NETCONF NACM |
| 8 | Logging and the audit trail | auditd, journald, log forwarding; what a good audit log must capture |
| 9 | Attacker methodology and recon | Passive recon, OSINT, the cyber kill chain and MITRE ATT&CK overview |
| 10 | Level 1 capstone | Harden one Linux host end to end; write it up as your first GitHub repo |

### Level 2: Core practitioner (Weeks 11–24)

| Wk | Topic | Key hands-on |
| --- | --- | --- |
| 11 | Network scanning and enumeration | Nmap deep dive incl. NSE scripts; fingerprint your lab services |
| 12 | Traffic analysis | Wireshark and Zeek; spot normal vs suspicious flows |
| 13 | Layer 2 and LAN attacks | ARP spoofing, DHCP starvation, VLAN concepts in a lab (never on real nets) |
| 14 | DNS and network protocol security | DNS spoofing lab, DoH/DoT, and securing SNMP/management planes |
| 15 | Firewalls and segmentation | nftables/iptables, zero-trust segmentation, micro-segmentation concepts |
| 16 | VPN and IPsec/WireGuard | Stand up WireGuard; inspect the tunnel; compare IPsec |
| 17 | Web security foundations | HTTP, cookies, sessions; set up OWASP Juice Shop and Burp Suite |
| 18 | Injection: SQL and command | Exploit then fix a vulnerable app you write in Python/FastAPI |
| 19 | XSS, CSRF, SSRF | Exploit each in the lab; add the correct defence and a test |
| 20 | Authentication and session flaws | Broken auth, JWT tampering, insecure session handling |
| 21 | API security | REST/GraphQL abuse, BOLA/IDOR, rate limiting; use crAPI |
| 22 | Vulnerability management | OpenVAS/Nessus Essentials, CVSS scoring, patch prioritisation |
| 23 | Security+ review and practice exams | Full-length practice tests; close weak domains |
| 24 | Security+ exam window | Sit the exam; write a lessons-learned note |

## Curriculum: Levels 3 to 5

### Level 3: Offence and defence in depth (Weeks 25–40)

| Wk | Topic | Key hands-on |
| --- | --- | --- |
| 25 | Exploitation concepts and Metasploit | Use Metasploit against Metasploitable; understand payloads and listeners |
| 26 | Linux privilege escalation | Enumerate and escalate on a lab box; LinPEAS; fix each path |
| 27 | Windows fundamentals for security | Stand up Windows Server + client VMs; registry, services, event logs |
| 28 | Active Directory basics | Build a small domain; users, groups, GPOs |
| 29 | AD attacks | Kerberoasting, pass-the-hash concepts in your own lab |
| 30 | Lateral movement and persistence | Map ATT&CK techniques to evidence they leave |
| 31 | Build the SIEM | Elastic Stack in Docker; ship Linux and Windows logs |
| 32 | Detection engineering **+ detection-as-code** (v2) | Write detection rules; tune false positives; **manage rules as code (Sigma → Elastic), version and test them in Git** |
| 33 | Threat hunting **+ agentic-SOC build** (v2) | Hunt from a hypothesis using ATT&CK; **build a small agentic workflow (LangGraph/CrewAI): an LLM pulls Elastic alerts, enriches with threat intel, and drafts a detection — human-in-the-loop, guarded by agent authorisation** |
| 34 | Endpoint telemetry | Sysmon on Windows, auditd on Linux; Sigma rules |
| 35 | Incident response process | Triage, contain, eradicate, recover; run a tabletop |
| 36 | Digital forensics basics | Disk and memory artefacts; timeline a compromised host |
| 37 | Log analysis at scale | Correlate multi-host attacks in the SIEM |
| 38 | Awareness: binary exploitation | One-week tour: buffer overflow in GDB; ASLR, NX, canaries |
| 39 | Awareness: malware analysis | Static/dynamic triage of a safe sample; strings, objdump, ltrace |
| 40 | Level 3 capstone + pick specialisation | Detect and document a full attack chain end to end (mini-SOC repo now includes the agentic triage piece) |

### Level 4: Cloud-native and cloud (Weeks 41–62)

| Wk | Topic | Key hands-on |
| --- | --- | --- |
| 41–42 | Docker security and container escapes | Privileged containers, exposed socket, capabilities; harden images |
| 43–44 | Image and supply-chain security | Trivy scanning, image signing (cosign), SBOMs |
| 45–50 | Kubernetes administration (CKA) | kind cluster, RBAC, workloads, networking, storage, troubleshooting |
| 51 | CKA exam window | Sit CKA |
| 52–53 | K8s network policies and isolation **+ Cilium/eBPF** (v2) | Default-deny, namespace isolation, CNI policy; **Cilium eBPF network policy + Hubble flow observability** |
| 54–55 | K8s runtime and admission control **+ Tetragon** (v2) | Falco, OPA/Gatekeeper or Kyverno, Pod Security Standards; **Tetragon (eBPF) runtime enforcement and process visibility** |
| 56 | kube-bench and CIS hardening | Benchmark and remediate a cluster |
| 57–58 | AWS security foundations **+ Terraform/IaC security** (v2) | Free-tier account, IAM least privilege, CloudTrail, billing alarm; **provision with Terraform, scan with tfsec/Checkov, gate with OPA policy-as-code** |
| 59 | AWS detection and data protection | GuardDuty, KMS, S3 security; flaws.cloud labs |
| 60–61 | CKS focused prep | Full CKS domain drills on the cluster |
| 62 | CKS exam window | Sit CKS |

### Level 5: Architect (Weeks 63–78)

| Wk | Topic | Key hands-on |
| --- | --- | --- |
| 63–64 | Security architecture and zero trust | Design a zero-trust reference architecture for NetMind |
| 65–66 | Threat modelling at system scale | Full STRIDE + attack trees on the capstone design |
| 67–68 | Secure SDLC and DevSecOps | CI/CD security gates, secrets management, IaC scanning (build on the Level 4 Terraform work) |
| 69–71 | AI and LLM security | Prompt injection, RAG poisoning, agent authorisation; secure an AI agent (ties to the Level 3 agentic-SOC build) |
| 72–75 | Capstone build and write-up | Secure, observable, permissioned version of NetMind |
| 76–78 | CISSP preparation | 8-domain review; practice exams; book the exam |

## Portfolio projects
Each level produces one GitHub repo. This portfolio, not the certificates, is what shows a hiring manager you can do the work. Every repo follows the same shape: problem → architecture → attack or failure → evidence → detection → fix → tests → write-up.

| Level | Repo | What it demonstrates |
| --- | --- | --- |
| 1 | linux-hardening-lab | You can secure and audit a Linux host and reason about privilege |
| 2 | secure-fastapi-lab | You can find, exploit and fix web/API vulnerabilities, with tests |
| 3 | mini-soc | You can build detections **as code** and investigate an attack chain in a SIEM, **with an LLM-assisted triage/detection agent** |
| 4 | k8s-security-lab | You can harden a real cluster **(eBPF/Cilium/Tetragon)** and secure an AWS footprint **with Terraform + policy-as-code** |
| 5 | netmind-secure (capstone) | You can architect security into an AI-augmented network platform |

**Why the capstone reuses NetMind.** It ties this path to your existing flagship project and lets you demonstrate the rare combination of networking, AI, cloud, automation and security in one place, at architect level. That is your strongest differentiator.

## Project home: the cyber-forge repo
The plan lives in this document; the learning itself lives in the private GitHub repo **cyber-forge** (`github.com/pacificpatel165/cyber-forge`), cloned on your Ubuntu, with a Confluence mirror (personal space → CyberForge). Each week is one folder with your five parts (`01-theory.md`, `02-lab.md`, `03-questions.md`, `04-practice.md`, `05-deep-dive.md`) plus `notes.md`. You review and commit; nothing is lost when the daily task resets, because the content is version-controlled by you.

## AI/ML security spine
AI/ML is woven through every level and maps onto your NetMind work (ML anomaly detection on network telemetry). Three faces:
1. **Defensive ML** — network/log anomaly detection, UEBA, malware and phishing classifiers.
2. **AI-augmented SOC** — LLMs for alert triage, threat-intel summarisation, detection-as-code (now built hands-on in Level 3).
3. **Attacking AI** — adversarial ML (evasion, poisoning) and LLM security (prompt injection, RAG poisoning, the OWASP LLM Top 10, agent authorisation).

| Level | AI/ML thread |
| --- | --- |
| 1 | How ML detection differs from signatures; organise your captures as future training data |
| 2 | ML-based network anomaly detection on captured flows |
| 3 | Elastic ML jobs for log/behaviour anomalies; **agentic-SOC triage build** |
| 4 | Securing ML in containers and cloud; model supply chain |
| 5 | LLM security + adversarial ML (deep block), then the secure-AI capstone |

This front-runs the AI/LLM content in Security+ SY0-801 and covers the bulk of what CompTIA SecAI+ and the forthcoming ISC2 AI cert test.

## Automation spine (v2)
Automation is the multiplier the market is paying for: current listings favour networking + security + automation combined, and pure networking or pure security less so. Like the AI/ML spine, automation runs through every level rather than sitting in one module.

| Level | Automation thread |
| --- | --- |
| 1 | Script your lab build and teardown; make labs reproducible |
| 2 | Automate scanning/enumeration and evidence capture; parse results in Python |
| 3 | **Detection-as-code** (Sigma/rules in Git, tested and versioned) and an **agentic-SOC workflow** (LLM triage/enrichment/detection drafting) |
| 4 | **Policy-as-code** for Kubernetes (OPA/Kyverno) and cloud (**Terraform + tfsec/Checkov/OPA**); eBPF-based runtime enforcement |
| 5 | **DevSecOps**: CI/CD security gates, secrets management, IaC scanning in the capstone pipeline |

The three faces mirror the job market: **SOAR/detection-as-code** (blue-team automation), **IaC/policy-as-code** (cloud-native automation), and **agentic SOC** (LLM-driven workflows, guarded by agent authorisation — the safe-by-design version of what the OWASP LLM Top 10 warns about).

## Budget, tracking and the daily task
**Certification budget (core path).** About $1,633 in exam fees over 18 months (Security+ $439, CKA $445, CKS $445, CISSP $749), spread out. Optional AI-security certs (SecAI+ ~$400; ISC2 AI cert TBA) add on top only if you choose them. Everything else — the labs, TryHackMe/HTB free tiers, Elastic, AWS free credits, Professor Messer videos — is free.

**Tracking progress.** This document is the master plan. `PROGRESS.md` in the repo holds the live status (current level, week, repos done); update it as you go.

**First step.** Week 1 (build and isolate the lab) is written and delivered. Commit it, then Week 2 (threat modelling) is next. The daily task will switch to generating each week's five files for you to review and commit into cyber-forge.