# Progress tracker

Update this as you finish each week. The daily lesson advances only when the current week is marked done.

| Level | Week | Topic | Status | Repo notes done? | Date |
| --- | --- | --- | --- | --- | --- |
| 1 | 01 | Build and isolate the lab | Done | Yes | 2026-10-02 |
| 1 | 02 | Threat modelling and attacker mindset | Done (revisit later) | Yes | 2026-10-11 |
| 1 | 03 | Linux security internals | Done | Yes | 2026-10-14 |
| 1 | 04 | Cryptography that matters | Done | Yes | 2026-10-23 |
| 1 | 05 | PKI, certificates and TLS | Done | Yes | 2026-10-28 |
| 1 | 06 | Passwords, hashing and JWTs | Done | Yes | 2026-10-28 |
| 1 | 07 | OAuth2, OIDC, MFA and sessions | Done | Yes | 2026-10-31 |
| 1 | 08 | Access control — RBAC, ABAC & NETCONF NACM | Done | Yes | 2026-10-31 |
| 1 | 09 | Logging and the audit trail | In progress | Yes | 2026-11-01 |
| 1 | 10 | Attacker methodology & recon | In progress | Yes | 2026-11-01 |
| 1 | 11 | Level 1 capstone — harden one host end to end | In progress | Yes | 2026-11-01 |
| 2 | 12 | Network scanning & enumeration (Nmap + NSE) | In progress | Yes | 2026-11-22 |
| 2 | 13 | Traffic analysis (Wireshark + Zeek) | In progress | Yes | 2026-11-22 |
| 2 | 14 | Layer-2 & LAN attacks (ARP spoofing, DHCP) | In progress | Yes | 2026-11-22 |
| 2 | 15 | DNS & protocol security (spoofing, DoH/DoT, SNMP/NETCONF) | In progress | Yes | 2026-11-22 |
| 2 | 16 | Firewalls and segmentation (nftables, zero trust) | Not started | Yes | 2026-12-30 |
| 2 | 17 | VPN: WireGuard and IPsec | Not started | Yes | 2026-12-30 |
| 2 | 18 | Web security foundations (HTTP, cookies, sessions) | Not started | Yes | 2026-12-30 |
| 2 | 19 | Injection: SQL and command | Not started | Yes | 2026-12-30 |
| 2 | 20 | XSS, CSRF and SSRF | Not started | Yes | 2026-12-30 |
| 2 | 21 | Authentication and session flaws (JWT) | Not started | Yes | 2026-12-30 |
| 2 | 22 | API security (BOLA, mass assignment, rate limits) | Not started | Yes | 2026-12-30 |
| 2 | 23 | Vulnerability management (scan, CVSS, prioritise) | Not started | Yes | 2026-12-30 |
| 2 | 24 | Security+ review and practice exam | Not started | Yes | 2026-12-30 |
| 2 | 25 | Security+ exam window | Not started | Yes | 2026-12-30 |

_Status values: Not started / In progress / Done. Add rows as you go._

> **Plan change (28 Oct 2026):** Week 6 (Authentication & identity) was split for depth. **Week 6 = passwords, hashing & cracking + JWT forge-tests** (container-only). **Week 7 = OAuth2/OIDC + MFA + sessions.** This shifts the original Week 7 (Access control / RBAC-ABAC-NACM) to **Week 8**, and every later week by one.

> **Level 2 started (22 Nov 2026).** Core practitioner, repo **Weeks 12–25** (the plan's Weeks 11–24, carrying the +1 shift above), ending with the **Security+** exam window. Level 2 moves off the single WSL box to a **VirtualBox Kali + multi-VM host-only lab** (`192.168.56.0/24`) — build it once from **`level-2-core-practitioner/LEVEL-2-LAB-SETUP.md`**; every Level 2 week attacks those VMs. Portfolio repo for this level: **`secure-fastapi-lab`** (built across the web/API weeks 18–22). See **Portfolio repos** below for both repositories.

## Revisit later
Topics closed for now but worth a second pass once more terminology has built up.

| From | What to revisit | Why | Natural revisit point |
| --- | --- | --- | --- |
| Week 02 | Lab Part C (attack tree + MITRE ATT&CK mapping) and Part D — understood, not done hands-on | Ran long in a single day | Week 10 capstone (light pass) |
| Week 02 | `04-practice.md` session | Not completed — took too long | Week 10 capstone |
| Week 02 | `05-deep-dive.md` links | Only skimmed; too many sources for one day | Level 5, Weeks 65–66 (threat modelling at system scale) |

## Next pending (content to build, decided 30 Dec 2026)
| Order | Item | State |
| --- | --- | --- |
| 1 | Cyber-Range Phase 1: recon toolkit, own lab only (separate `cyber-range` repo) | Pending |
| 2 | Level 3 starter: Windows and Active Directory lab setup guide and first weeks | Pending |

## Portfolio repos
| Repo | State |
| --- | --- |
| `secure-fastapi-lab` | Published |
| `linux-hardening-lab` | Baseline ready; apply the runbook and add the "after" report |

## Certifications
- [ ] Security+  (target ~Apr 2027)
- [ ] CKA  (target ~late 2027)
- [ ] CKS  (target ~late 2027)
- [ ] CISSP  (target ~early 2028)
