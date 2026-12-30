# Week 2 · Threat modelling — Questions

> Do these closed-book (Saturday, ~60 min). Mix of Security+/CISSP-style recall and NetMind-applied reasoning. Answers are hidden under each level — write your answer *first*, then click **Show … answers** to check.

## 🟩 Basic (recall the vocabulary)

**B1.** Name the six STRIDE categories and the security property each one violates.

**B2.** In a data-flow diagram, what are the five element types, and which shape represents each?

**B3.** What is a *trust boundary*, in one sentence? Give one example from networking.

**B4.** STRIDE is a defender's sweep across every element. What technique represents the *attacker's* view of a single goal, and what do its **AND** vs **OR** nodes mean?

**B5.** Adam Shostack's framework is "four questions." What are they?

<details><summary>🟩 Show Basic answers</summary>

**B1.** Spoofing→Authentication; Tampering→Integrity; Repudiation→Non-repudiation; Information disclosure→Confidentiality; Denial of service→Availability; Elevation of privilege→Authorisation.

**B2.** External entity (rectangle), Process (circle), Data store (two parallel lines), Data flow (arrow), Trust boundary (dashed line).

**B3.** A line where the level of trust changes, so everything crossing it must be checked. Networking example: the boundary between the management plane and the data plane (or between a DMZ and the internet, enforced by a firewall).

**B4.** An **attack tree**. **OR** node = any one child achieves the parent (alternative paths); **AND** node = all children are required together.

**B5.** What are we building? What can go wrong? What are we going to do about it? Did we do a good job?

</details>

## 🟦 Intermediate (apply it)

**M1.** For a **data flow** (an arrow on the DFD), three STRIDE letters typically apply and three typically don't. Which three apply, and why can't the other three happen to a wire?

**M2.** NetMind keeps an **append-only, immutable audit log**. Which STRIDE threat does this primarily counter, and on which DFD element type does that threat live?

**M3.** Your pytm run produces 521 findings. Your manager asks for "the threat model." Why is the 521-line report *not* the answer, and what do you hand over instead? Describe the filter you apply.

**M4.** The NetMind diagnosis assistant sends a prompt (built from telemetry + retrieved docs) to a local Ollama LLM. Name one **Spoofing/Tampering** threat and one **Information-disclosure** threat on this path, and say which gets worse if you switch Ollama for an external Groq/Gemini provider.

**M5.** Map each to the correct STRIDE letter: (a) a read-only operator pushes a config; (b) someone sniffs an unencrypted gNMI session; (c) a flood of fake anomalies hides a real one; (d) a change lands on a device with no record of who approved it.

<details><summary>🟦 Show Intermediate answers</summary>

**M1.** **Tampering, Information disclosure, Denial of service** apply (you can alter, read, or block data in transit). **Spoofing, Repudiation, Elevation of privilege** are properties of *entities/processes*, not a wire — a flow has no identity to spoof, takes no action to repudiate, and holds no privileges to elevate. (Spoofing of the *endpoints* is modelled on the endpoints.)

**M2.** **Repudiation**. It lives on the audit-log **data store** (a store that *is* the record). Append-only/immutability means a past action can't be erased or altered, so "who approved this change?" has a trustworthy answer.

**M3.** The raw report is a generic candidate list (much of it CAPEC web-app patterns irrelevant to a gRPC/NETCONF pipeline) — it's an input, not a conclusion. You hand over a **filtered shortlist**: keep only findings that (a) sit on or cross a trust boundary you care about and (b) are actually possible given the real protocols and existing controls, organised by STRIDE, each with a response. ~12 real threats, not 521.

**M4.** *Spoofing/Tampering:* poison the retrieved context (RAG poisoning of Chroma) or forge the telemetry so the prompt is built from attacker-chosen data → the LLM is grounded in lies. *Information disclosure:* the prompt contains device config/topology; if it leaks, that's recon gold. The info-disclosure threat gets **worse with an external provider** — the prompt (with config/topology) now leaves your trust boundary and goes to a third party over the internet. (Mitigation for local Ollama is simply that the data never leaves the host.)

**M5.** (a) Elevation of privilege; (b) Information disclosure; (c) Denial of service; (d) Repudiation.

</details>

## 🟪 Advanced (reason like an architect)

**A1.** NetMind's design claims "least-privilege credential scoping," but the author found the local AAA can't scope per-leaf. In threat-model terms: which STRIDE threat is therefore **only partially mitigated**, what *compensating* controls carry the load instead, and how would you write this residual risk so it's honest rather than hidden?

**A2.** Build a three-level attack tree (root + at least two OR branches + leaves) for the goal **"exfiltrate the network's configuration history."** For one leaf, name the control that blocks it and the ATT&CK-style evidence it would leave.

**A3.** A colleague says: "The LLM is the risk — we need to make the AI trustworthy before we ship." Using NetMind's actual architecture, argue the opposite: why the correct security goal is to make an *untrustworthy* AI proposal **harmless by construction**, and which specific controls achieve that.

**A4.** You add a new flow to NetMind: the diagnosis assistant now also queries an **external threat-intel API** over the internet. Walk the four-question framework for just this change — what did you add (boundary crossed?), what can go wrong (two threats), what will you do (control + detection), and how do you keep the threat model from drifting?

<details><summary>🟪 Show Advanced answers</summary>

**A1.** **Elevation of privilege** is only partially mitigated — an approved-but-wrong (or compromised-executor) change has more blast radius than remediation needs, because the credential can't be scoped to just the required leaves. Compensating controls: the **human approval gate** (default-deny — a human sees the change first) and the **immutable audit log** (every change is attributable and reviewable). Honest write-up: *"Per-leaf credential scoping is not achievable on this device's AAA. The residual elevation-of-privilege risk is accepted and compensated by the approval gate and audit log, which are therefore load-bearing and must not be weakened or bypassed."* That names the gap instead of claiming a control you don't have.

**A2.** Example:
```
GOAL: exfiltrate the network's configuration history
├─ OR  read it from the store that holds it
│      ├─ reach Chroma/Prometheus/config-history store unauthenticated
│      └─ query the diagnosis assistant to summarise config history for you
└─ OR  capture it in transit
       ├─ sniff an unencrypted management/telemetry session
       └─ sit in the middle of a NETCONF/gNMI flow (AiTM)
```
Leaf "sniff an unencrypted session" → control: encrypt + authenticate management sessions (gNMI/NETCONF over TLS/SSH). Evidence: a new gNMI/NETCONF peer that isn't an allowlisted collector/executor (ATT&CK T1557 Adversary-in-the-Middle / T1040 Network Sniffing).

**A3.** "Trustworthy AI" is unachievable as a guarantee — an LLM can always be wrong or manipulated, so betting safety on its correctness is betting on the thing you can't control. NetMind inverts this: the AI is *assumed* untrustworthy, and the **system around it** makes a bad proposal harmless — (1) **default-deny human approval** means no proposal reaches a device unseen; (2) the **gate is a hard boundary** the AI can't cross on its own; (3) the **immutable audit log** makes every proposal and decision reviewable; (4) the **executor verifies against real device state** rather than trusting the RPC "ok." The LLM's trustworthiness becomes irrelevant to safety — that's architecture doing the work, not prompt-engineering hope.

**A4.** *What did you add:* a new **data flow** from the diagnosis assistant across the **External/Internet boundary** to a third-party API. *What can go wrong:* (1) Information disclosure — the query may carry device/topology context to a third party; (2) Tampering/Spoofing — the API's response could be attacker-influenced and feed the diagnosis/proposal, or the endpoint could be impersonated. *What you'll do:* send only non-sensitive indicators (strip config/topology); pin/authenticate the endpoint (TLS, known cert); treat its response as untrusted input to the (already-gated) proposal; detect on unexpected egress destinations. *Keep it from drifting:* add the new `ExternalEntity` + `Dataflow` to `netmind_tm.py` and the Threat Dragon model, regenerate the report, and commit — the model changes in the same PR as the code.

</details>
