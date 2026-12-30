# Week 2 · Threat modelling & the attacker mindset — Theory

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> **Monday · ~45 min.** The goal of this week: look at any system you've designed and answer, systematically, *"how would an attacker come at this, and where are my trust boundaries?"* — then produce a real, version-controlled threat model of **NetMind AI** that seeds your Level-5 capstone.

---

## Contents

- [Why this is *your* superpower, not a chore](#why-this-is-your-superpower-not-a-chore)
- [The whole discipline in four questions](#the-whole-discipline-in-four-questions)
- [Question 1 — "What are we building?": the DFD](#question-1--what-are-we-building-the-dfd)
  - [Trust boundaries are security zones — you already own this](#trust-boundaries-are-security-zones--you-already-own-this)
- [Question 2a — "What can go wrong?": STRIDE](#question-2a--what-can-go-wrong-stride)
  - [STRIDE on NetMind, so it's concrete](#stride-on-netmind-so-its-concrete)
- [Question 2b — the attacker's view: attack trees](#question-2b--the-attackers-view-attack-trees)
- [The attacker mindset: kill chain & MITRE ATT&CK](#the-attacker-mindset-kill-chain--mitre-attck)
- [This week, applied to NetMind](#this-week-applied-to-netmind)

---

## Why this is *your* superpower, not a chore

Most people meet threat modelling as a compliance checkbox. For you it's the opposite: it's the single discipline where 18 years of protocol and systems design converts directly into security seniority. You already think in **planes** (management / control / data), in **zones**, in "who is allowed to talk to whom." Threat modelling just gives that instinct a shared vocabulary — *trust boundary, STRIDE, attack tree* — that an interviewer, a CISSP exam, and a design review all recognise. An architect who can run a threat model in a whiteboard session is worth more than one who can only name tools.

And it's the cheapest security control that exists. A threat found on a diagram costs a sentence to fix. The same threat found in production costs an incident. This is "shift left" made concrete: you are attacking the *design*, before any attacker can attack the *system*.

---

## The whole discipline in four questions

Everything below is scaffolding for four questions (Adam Shostack's framing — the one worth memorising):

1. **What are we building?** → draw the **data-flow diagram (DFD)** and mark the **trust boundaries**.
2. **What can go wrong?** → sweep each element with **STRIDE**; chase the worst goals with **attack trees**.
3. **What are we going to do about it?** → for each real threat: mitigate, detect, accept, or transfer.
4. **Did we do a good job?** → re-check the model against the design; prove each control actually holds.

If you ever freeze in a review, fall back to these four. They *are* threat modelling.

---

## Question 1 — "What are we building?": the DFD

A threat model runs on one diagram: the **data-flow diagram**. Not a network diagram, not a UML class diagram — a DFD shows **where data goes and who touches it**, because that's where attackers live. It has exactly five kinds of thing:

| DFD element | Shape (convention) | What it is | NetMind example |
|---|---|---|---|
| **External entity** | rectangle | an actor/system *outside* your control that talks to the system | the human approver; an external LLM API (Groq/Gemini) if enabled; `ghcr.io` |
| **Process** | circle | code that transforms data | gnmic collector, anomaly detector, diagnosis assistant, config-push executor |
| **Data store** | two parallel lines | data at rest | Prometheus TSDB, Chroma vectors, `netmind-telemetry.jsonl`, the audit log |
| **Data flow** | arrow | data moving between the above | gNMI stream, PromQL query, the NETCONF config push |
| **Trust boundary** | dashed line | a line where the level of trust *changes* | the human-approval gate; the device management plane; the LLM edge |

The craft is at the right **altitude**. Too high ("the AI layer") hides the threats; too low (every function call) drowns you. The sweet spot is the one you already use for network design: **one box per thing that could be separately compromised, owned, or mis-scoped.** The config-push executor is its own box because it holds the credential that touches real devices. The LLM is its own box because it's the untrusted brain.

### Trust boundaries are security zones — you already own this

A **trust boundary** is any line where *who or what you trust changes*: user → kernel, internet → DMZ, one tenant → another, unauthenticated → authenticated. Everything that crosses a boundary is an attack surface and must be checked.

You have modelled this your whole career. The **management plane vs the data plane** is a trust boundary — it's why you never let device telemetry reach the config interface directly. **NETCONF NACM** (the access-control model that scopes *which* YANG subtree a user may touch) is a trust-boundary enforcement mechanism. A firewall between zones is a trust boundary made of iptables rules. Threat modelling simply says: *draw those lines explicitly, then interrogate every arrow that crosses one.*

The highest-value boundary in NetMind is the **human-approval gate**. On its input side sits an LLM you have decided to treat as untrusted; on its output side sits a credential that can reconfigure a production router. That dashed line is where the whole security argument of the system lives — and this week you'll prove it.

---

## Question 2a — "What can go wrong?": STRIDE

STRIDE is a **checklist against forgetting**. For each element (or each flow crossing a boundary) you ask: could each of these six happen here? It was built so you don't miss a category under pressure. The name is the six threats, and each is the violation of one security property:

| Letter | Threat | Property it violates | Plain meaning | Networking analogy |
|---|---|---|---|---|
| **S** | **Spoofing** | Authentication | pretending to be someone/something else | a device forging a neighbour's source IP / router-ID |
| **T** | **Tampering** | Integrity | changing data or code without authorisation | modifying a config in flight; a corrupted LSA |
| **R** | **Repudiation** | Non-repudiation | doing something and denying it, with no proof | a change with no audit trail of who pushed it |
| **I** | **Information disclosure** | Confidentiality | reading data you shouldn't | sniffing an unencrypted management session |
| **D** | **Denial of service** | Availability | making the system unusable | a control-plane flood; CPU-starving the RE |
| **E** | **Elevation of privilege** | Authorisation | gaining rights you weren't granted | a read-only operator writing config |

A useful shortcut — **STRIDE maps to element type** (this is why the DFD matters):

- **External entities** → **S**, **R** (they authenticate to you; they can deny actions).
- **Processes** → the full **STRIDE** (they're code; anything can go wrong).
- **Data stores** → **T**, **I**, **D**, and **R** if they *are* the log (tamper the audit log = repudiation).
- **Data flows** → **T**, **I**, **D** (you can't spoof or elevate a wire, but you can read, change, or block it).

### STRIDE on NetMind, so it's concrete

- **S — Spoofing:** a rogue host forges gNMI telemetry so the collector ingests attacker-chosen "measurements"; or someone impersonates the **approver** at the gate.
- **T — Tampering:** poison the **Chroma** store (RAG) so the diagnosis LLM is grounded in attacker-planted "runbooks"; tamper `netmind-telemetry.jsonl`; tamper the proposed config between proposal and push.
- **R — Repudiation:** a config reaches a device but the **audit log** can be edited, so "who approved this?" has no trustworthy answer. (NetMind's *immutable append-only* log is the control that kills this — a decision you can defend.)
- **I — Information disclosure:** telemetry or device config history leaks (it reveals topology, addressing, weaknesses); or the LLM prompt/response leaks sensitive context to an external provider if Groq/Gemini is enabled.
- **D — Denial of service:** flood the telemetry stream to drown real anomalies; or hammer the anomaly detector / Ollama so diagnosis stalls during a real incident.
- **E — Elevation of privilege:** the big one — an AI-proposed change reaches a device **without** passing the gate, or the push credential is scoped wider than remediation needs (NetMind's honest finding: the local AAA *can't* do per-leaf scoping, so this E-threat is only partly mitigated and the gate + audit log carry the load).

Notice how the model turns a vague worry ("what if the AI is wrong?") into specific, testable threats tied to specific boundaries. That is the entire value.

---

## Question 2b — the attacker's view: attack trees

STRIDE is the **defender sweeping every element**. An **attack tree** is the **attacker chasing one goal** — the complement. You put the attacker's objective at the root and decompose it into the ways to achieve it.

```
GOAL: push a malicious config to a production device
├─ OR  make the AI propose a harmful change
│      ├─ AND poison the RAG store (Chroma) with a fake runbook
│      │       └─ reach Chroma's :8000 REST API (no auth today)
│      └─ OR  forge telemetry so a harmful remediation looks correct
├─ OR  bypass the approval gate entirely
│      ├─ reach the config-push executor directly
│      └─ OR compromise the approver (phish / session theft)
└─ OR  abuse the push credential
       └─ credential scoped too wide (AAA can't scope per-leaf) → extra blast radius
```

- **OR nodes**: *any* child achieves the parent (alternatives). **AND nodes**: *all* children are required together.
- **Leaves** are concrete attacker actions you can reason about: how hard, how likely, what it costs, and — crucially — **which of your controls blocks that branch**.
- Trace each path to a control. A branch that reaches the goal **without hitting a control** is your real risk. In NetMind, every "make the AI lie" branch still terminates at the **human gate** — that's the design working. The "abuse the credential" branch is the one that leaks past, because scoping is weak: exactly the honest gap your README names.

STRIDE finds *breadth* (did I miss a category anywhere?); attack trees find *depth* (can a determined attacker actually chain a path to a goal my controls don't cover?). You want both.

---

## The attacker mindset: kill chain & MITRE ATT&CK

Threat modelling is structured paranoia, and it's sharper when you think like the adversary. Two maps make the mindset concrete:

**The Cyber Kill Chain** (Lockheed Martin) — the *stages* of an intrusion, in order: **Reconnaissance → Weaponisation → Delivery → Exploitation → Installation → Command & Control → Actions on Objectives.** It's linear and attacker-centric; useful for asking "at which stage would I first *see* this, and where could I break the chain?" Breaking any one link stops the attack.

**MITRE ATT&CK** — a living, evidence-based **matrix of real-world tactics and techniques** (what attackers actually do, observed in the wild). Columns are **tactics** (the *why*: Initial Access, Persistence, Privilege Escalation, Lateral Movement, Exfiltration…); cells are **techniques** (the *how*: e.g. *T1557 Adversary-in-the-Middle*, *T1565 Data Manipulation*). It's not linear — it's a vocabulary. Its power for you: it connects a STRIDE threat to **concrete techniques**, which in turn tell you **what evidence they leave** — the bridge from threat model to detection (Level 3's whole job).

How they fit together, in one line: **STRIDE** says *what property can be violated*, the **attack tree** says *how an attacker chains steps to a goal*, and **ATT&CK** says *what that step looks like in the real world and in your logs*. You'll do a light ATT&CK mapping on Thursday; the deep detection work is Level 3.

---

## This week, applied to NetMind

You'll model the **detect → diagnose → propose → approve → execute** write-back loop — the path where an LLM's output can change a real network. You'll draw its DFD and trust boundaries in **Threat Dragon** (visual), rebuild the same model in **pytm** (as-code, so it lives in git and regenerates a STRIDE report on every change), decompose the "push a malicious config" goal into an **attack tree**, and finish by mapping each top threat to a **mitigation + a detection idea** — then *proving* which of NetMind's existing controls actually hold. The honest credential-scoping gap is the centrepiece: a threat model earns its keep precisely when it tells you a control you *thought* you had isn't really there.

**The learning loop, this week:** understand it (today) → see it (draw the model) → break it (attack tree) → fix it (mitigations) → detect it (ATT&CK → evidence) → write it up (your `netmind-threat-model` deliverable). You learn the attack so you can design the defence.
