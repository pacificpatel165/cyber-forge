# Week 24 · Practice: six missions

> [!CAUTION]
> Use only your own isolated lab (`192.168.56.0/24`) or the sample files.

```mermaid
flowchart LR
  M1["1. Baseline mock<br/>45 min"]
  M2["2. Build the plan<br/>10 min"]
  M3["3. Tick objectives<br/>30 min"]
  M4["4. Governance sprint<br/>40 min"]
  M5["5. Error log<br/>15 min"]
  M6["6. Second mock<br/>45 min"]
  B["Boss: teach it"]
  M1 --> M2 --> M3 --> M4 --> M5 --> M6 --> B
  style M1 fill:#0f7a45,color:#fff,stroke:#0f7a45
  style M2 fill:#1363d2,color:#fff,stroke:#1363d2
  style M3 fill:#6a35c9,color:#fff,stroke:#6a35c9
  style M4 fill:#94552c,color:#fff,stroke:#94552c
  style M5 fill:#b82424,color:#fff,stroke:#b82424
  style M6 fill:#0b6f80,color:#fff,stroke:#0b6f80
  style B fill:#1b1a17,color:#ffcb2e,stroke:#ffcb2e
```

Try first. Then the hint. Then the commands.

## 🟩 Mission 1: Baseline mock (45 min)

**Goal:** Sit mock-exam.html without notes.

<details><summary>💡 Hint</summary>

Timer on.

</details>

<details><summary>⌨️ Commands</summary>

**Browser**

```bash
open mock-exam.html
```

</details>

- [ ] **Done when:** Five domain scores written down.

## 🟦 Mission 2: Build the plan (10 min)

**Goal:** Turn scores into hours.

<details><summary>💡 Hint</summary>

study_plan.py

</details>

<details><summary>⌨️ Commands</summary>

**Week folder**

```bash
python3 -B demo/study_plan.py 40 70 55 65 60 80
```

</details>

- [ ] **Done when:** Hours per domain in your calendar.

## 🟪 Mission 3: Tick objectives (30 min)

**Goal:** Download the objectives and mark green, amber, red.

<details><summary>💡 Hint</summary>

From comptia.org.

</details>

<details><summary>⌨️ Commands</summary>

**Browser**

```bash
comptia.org, Security+ V8
```

</details>

- [ ] **Done when:** Every objective has a colour.

## 🟫 Mission 4: Governance sprint (40 min)

**Goal:** Cover domain 5 basics.

<details><summary>💡 Hint</summary>

Policy, risk register, third parties, audits.

</details>

<details><summary>⌨️ Commands</summary>

**Paper**

```bash
risk : owner : treatment : review
```

</details>

- [ ] **Done when:** One sample register.

## 🟥 Mission 5: Error log (15 min)

**Goal:** Explain each wrong mock answer.

<details><summary>💡 Hint</summary>

Name the concept.

</details>

<details><summary>⌨️ Commands</summary>

**notes.md**

```bash
concept : why I missed it
```

</details>

- [ ] **Done when:** No entry says 'careless' only.

## 🟨 Mission 6: Second mock (45 min)

**Goal:** Repeat after a week.

<details><summary>💡 Hint</summary>

Compare domains.

</details>

<details><summary>⌨️ Commands</summary>

**Browser**

```bash
open mock-exam.html
```

</details>

- [ ] **Done when:** Weak domains improved.

## 🏁 Boss level: teach it (20 min)

Teach your weakest objective to someone in ten minutes.

- [ ] Done

## My notes / blockers

-
