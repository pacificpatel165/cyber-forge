# Week 11 · Level 1 capstone — Questions

> These double as interview prep: a capstone isn't just *doing* the hardening, it's being able to **explain your choices**. Answer without looking, then expand to check.

## 🟩 Basic (recall + understanding)

1. What does **defense in depth** mean, and why layer controls instead of relying on one strong one?
2. Name three **hardening domains** and the control each applies.
3. What is a **CIS Benchmark**, and why use one instead of inventing your own checklist?
4. Why **snapshot** before hardening, and which two changes risk **locking you out**?
5. What goes in the **before/after evidence**, and why does it matter for the write-up?

<details><summary>🟩 Show Basic answers</summary>

1. Layered controls so a failure at one layer is caught by the next — no single point of total failure. One strong lock on an open-plan room is worse than modest locks on every door: attackers chain weaknesses, so you want obstacles at the perimeter, network, host, identity, and data layers, with monitoring over all.
2. Any three: **firewall** (default-deny inbound), **SSH** (keys-only, no root), **accounts** (least privilege, no empty passwords), **kernel** (sysctl hardening), **filesystem** (no world-writable, SUID audit), **logging/audit** (auditd + forwarding), **patching** (unattended-upgrades), **time** (NTP/UTC).
3. A **CIS Benchmark** is the Center for Internet Security's consensus, versioned hardening checklist for a given OS — the industry reference for "what hardened means," item by item with rationale. You use it because it's vetted, comprehensive, and auditable; reinventing it risks missing things the community already catalogued (and "we follow CIS" is meaningful to auditors).
4. **Snapshot** so a bad change is a rollback, not a rebuild. The two lock-out risks: **enabling the firewall without allowing SSH first** (cuts your connection), and **disabling password auth before a working SSH key is in place** (no way back in). Keep a local console open for both.
5. The **before** and **after** audit scorecards (and before/after scans). They turn "I hardened it" into measured proof — the open findings you started with and the ones you closed. It's the difference between claiming competence and demonstrating it.

</details>

## 🟦 Mid (apply + analyse)

1. Why **default-deny** on the firewall rather than default-allow with blocks? And why allow SSH *before* `ufw enable`?
2. You set `PasswordAuthentication no`. What must be true first, and what attack does it defeat?
3. On the host you run **both** `rsyslog` and `auditd` — why both? And what does `auditctl ... -e 2` do?
4. The audit shows a **WARN** you decide **not** to fix. How do you handle that responsibly?

<details><summary>🟦 Show Mid answers</summary>

1. **Default-deny** is fail-closed: only what you explicitly allow is reachable, so a service you forgot about is *not* exposed. Default-allow-with-blocks is fail-open — every new service is reachable until you remember to block it. You **allow SSH first** because `ufw enable` starts enforcing immediately; without an `allow 22` rule it would drop your own SSH session the instant it turns on.
2. First, a **working SSH key** must be installed and tested (log in with the key, no password prompt) — otherwise you're locked out. It defeats **password guessing / brute-forcing** over SSH (Week 6's threat): with no password accepted, an attacker must steal a private key, not guess a secret.
3. **`rsyslog`** collects and (crucially) **forwards** general system/service logs off-host; **`auditd`** records **kernel-level** file-watch and syscall events that applications wouldn't log — "who wrote `/etc/passwd`." You want both: breadth + forwarding from rsyslog, tamper-evident who-touched-what from auditd. **`-e 2`** makes the audit rules **immutable until reboot**, so an intruder who gains root still can't quietly unload the watches.
4. Document it: record **what** the WARN is, **why** it's accepted (e.g. a service that genuinely must listen on a public interface, mitigated by the firewall + auth), and any **compensating control**. An accepted, justified risk is fine; an **undocumented** one is the problem. Note it in the write-up's "remaining WARNs" so a reviewer sees it was a decision, not an oversight.

</details>

## 🟪 Advanced (design + evaluate — architect level)

1. **Scale it:** how would you keep **100 NMS hosts** to this baseline, and prove compliance?
2. **Threat-model** this host (Week 2): choose its role, draw the trust boundaries, and say which hardening matters most and why.
3. A **new CVE** drops for a service on this host. Walk your response using the controls you built.
4. Your audit score is **95%**. Is the host "secure"? Argue both sides.

<details><summary>🟪 Show Advanced answers</summary>

1. Manual hardening doesn't scale — move to **config-as-code**: express the whole baseline as an **Ansible** playbook (idempotent, re-runnable), apply it to every host from inventory, and run it on a schedule so **config drift** is auto-corrected. Prove compliance by running an auditor (**Lynis**, or CIS-CAT against the CIS Benchmark, or your `harden_audit.sh` fleet-wide) on a schedule and **shipping the scores to Elastic** — a dashboard of per-host hardening scores, alerting when any host drops below baseline. Code defines the baseline; the scanner proves it; the SIEM watches it.
2. *(example)* Role: an **NMS collector** receiving device telemetry. **Trust boundaries:** the device network (semi-trusted) → the collector → the internal SIEM (trusted). **Most important hardening:** minimal **attack surface** (only the telemetry port open, management behind VPN) and **least privilege** (the collector service runs as a non-root, scoped account) — because it's network-exposed to many devices, any of which could be compromised; plus **auditd + forwarding** so a compromise of the collector is detected and can't erase its own tracks. Crypto/TLS matters for the telemetry channel; password policy matters less (service, not interactive). Threat-modelling first is what tells you *which* domains to prioritize.
3. **Detect/assess:** is the vulnerable version present and is the service **reachable**? (Your attack-surface work already minimized exposure — a CVE in a service bound to localhost or firewalled off is far lower risk.) **Contain:** if exploitable and exposed, firewall the port or stop the service until patched. **Patch:** `unattended-upgrades` may already have it; else apply the update. **Detect ongoing:** check logs/auditd for exploitation attempts (the Week-9 stream). **Verify:** re-run the audit and a scan; confirm the version is fixed and nothing was touched. The hardening you did turns a "drop everything" CVE into a "measured, contained" one.
4. **Secure-ish:** 95% means the known, checklist-able weaknesses are closed — a real, defensible baseline, far better than default. **Not "secure":** a score is against a **known** checklist; it says nothing about **unknown** vulnerabilities (zero-days), application-logic flaws, supply-chain risk, or a determined human attacker, and "95%" can hide that the missing 5% is the one thing that matters. Security is a **process, not a score** — the audit is a floor you maintain, not a finish line. Honest answer: the host is **well-hardened**, which is a strong claim; "secure" is a word to avoid.

</details>
