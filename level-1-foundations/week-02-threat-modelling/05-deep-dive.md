# Week 2 · Threat modelling — Deep dive

> Optional. Read what pulls you in. The goal isn't to finish the list — it's to know these exist so you can reach for the right one in a design review.

## The one document to internalise

- **The Threat Modeling Manifesto** — https://www.threatmodelingmanifesto.org/ — a short, vendor-neutral statement of values and principles by the people who wrote the field. Read the whole thing (it's one page). The four questions and "a journey, not a destination" come from here. If you quote one source in an interview, quote this.

## The method you'll keep using

- **Adam Shostack, *Threat Modeling: Designing for Security*** — the standard text; the four-question framework and the "think like an attacker is a trap, think about what can go wrong" argument are his. Skim the STRIDE and DFD chapters.
- **Shostack's "Fast, Cheap and Good" paper** and his free **Threat Modeling Intro** materials — https://shostack.org/resources/threat-modeling — practical, not academic.
- **Microsoft's STRIDE guidance** — the original source of STRIDE; useful for the per-element mapping (which letters apply to entity vs process vs store vs flow).

## The other methodologies — know when each fits

You default to **STRIDE** (threat-centric, great for a DFD). Know that the others exist and what they're *for*, so you can name them:

- **PASTA** (Process for Attack Simulation and Threat Analysis) — 7-stage, **risk- and business-centric**; heavier, ties threats to business impact. Reach for it when leadership wants risk framed in business terms.
- **LINDDUN** — **privacy** threat modelling (Linkability, Identifiability, Non-repudiation, Detectability, Disclosure, Unawareness, Non-compliance). The privacy counterpart to STRIDE; relevant the moment personal data enters a system (AstroLearn's student data, GDPR-style concerns).
- **Attack trees** — you used these; formalised by Bruce Schneier. Best for depth on a single high-value goal.
- **VAST** (Visual, Agile, Simple Threat modelling) — built for scaling across many teams/agile flows; more process than technique.
- **OCTAVE** — org-level risk assessment; heavyweight, enterprise. Named in CISSP; rarely hands-on.
- **DREAD** — an old **risk-*rating*** scheme (Damage, Reproducibility, Exploitability, Affected users, Discoverability). Mostly **deprecated** (scores are subjective and inconsistent) — know the name, don't rely on it. Modern practice rates with CVSS or a simple likelihood×impact.

One line to remember: **STRIDE finds threats, DREAD/CVSS rate them, attack trees chase one goal, LINDDUN covers privacy, PASTA ties to business risk.**

## The attacker's reference maps

- **MITRE ATT&CK** — https://attack.mitre.org/ — the matrix of real-world tactics/techniques. Browse the **Enterprise** matrix once; later, the **Containers** and **Cloud** matrices (directly relevant to NetMind's k3s/AWS and your Level 4). Each technique page lists detections and mitigations — the bridge to blue-team work.
- **MITRE D3FEND** — https://d3fend.mitre.org/ — the *defensive* counterpart: countermeasures mapped to ATT&CK techniques. Useful when turning "what can go wrong" into "what control answers it."
- **Lockheed Martin Cyber Kill Chain** — the 7-stage intrusion model; good for "where would I first see this, and where can I break the chain?"
- **CAPEC** — https://capec.mitre.org/ — the attack-pattern catalogue pytm's threat library draws from. Skimming it explains why your pytm report had 500 findings: it's pattern-matching a broad catalogue, and your job is to filter.

## The tools, properly

- **pytm** — https://github.com/OWASP/pytm — read the README's element reference and the `tm.py` examples; look at how the `threatlib` JSON maps element attributes to threats (that's *why* setting `isHardened`/`isEncrypted`/`protocol` changes the findings). Newer versions add an **`LLM`** element worth adopting as your AI work deepens.
- **OWASP Threat Dragon** — https://owasp.org/www-project-threat-dragon/ — docs, demo models, and the v2 desktop/web split. Its STRIDE-per-element generator is a good teacher.
- **Microsoft Threat Modeling Tool** — Windows-only, STRIDE-driven, auto-generates threats from a DFD. Worth a look since it's common in enterprises, but Threat Dragon + pytm cover you cross-platform.

## The forward link — AI/LLM threat modelling (your Level 5 preview)

NetMind puts an LLM in a loop that changes infrastructure, so these matter early even though the deep block is Level 5:

- **OWASP Top 10 for LLM Applications** — https://genai.owasp.org/ — *Prompt Injection (LLM01)*, *Training/Data Poisoning*, *Sensitive Information Disclosure*, *Excessive Agency*, *Insecure Output Handling*. Map these onto NetMind: RAG poisoning = data poisoning; the diagnosis prompt leaking config = sensitive disclosure; an AI that could push config unattended would be *excessive agency* — which NetMind's gate specifically prevents. NetMind is, in effect, a worked example of "bound the agency."
- **MITRE ATLAS** — https://atlas.mitre.org/ — ATT&CK for AI systems (adversarial ML + LLM techniques). The attacker-map for the AI spine of your course.
- **NIST AI RMF** — the governance framing SecAI+/ISC2-AI-cert test; skim for vocabulary.

## Where this sits in your certifications

- **Security+** — threat modelling, STRIDE, and the attacker frameworks appear in the "Threats, Attacks & Vulnerabilities" and architecture domains; SY0-801 adds AI/LLM threats (the OWASP LLM Top 10 material above front-runs it).
- **CISSP** — Domain 1 (Security & Risk Management) and Domain 3 (Security Architecture) expect you to *run* a threat model and reason about risk responses (mitigate/accept/transfer/avoid) — exactly Friday's table.
- Your **capstone** (`netmind-secure`) will open with the threat model you start this week. Level 5 Weeks 65–66 ("threat modelling at system scale") is this week, scaled up with full STRIDE + attack trees on the whole design.

## If you only do three things

1. Read the **Threat Modeling Manifesto** (10 minutes, whole career payoff).
2. Browse the **ATT&CK Enterprise matrix** until the tactic→technique shape clicks.
3. Skim the **OWASP LLM Top 10** and map three items onto NetMind — you'll have done AI threat modelling before most people have heard the term.
