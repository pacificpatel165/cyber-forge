# Week 25 · Practice: six missions

> [!CAUTION]
> Use only your own isolated lab (`192.168.56.0/24`) or the sample files.

```mermaid
flowchart LR
  M1["1. Set the date<br/>5 min"]
  M2["2. Booking check<br/>15 min"]
  M3["3. Final mock<br/>45 min"]
  M4["4. One page<br/>20 min"]
  M5["5. Rest<br/>10 min"]
  M6["6. Lessons note<br/>15 min"]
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

## 🟩 Mission 1: Set the date (5 min)

**Goal:** Run the countdown for your date.

<details><summary>💡 Hint</summary>

Plan says April 2027.

</details>

<details><summary>⌨️ Commands</summary>

**Week folder**

```bash
python3 -B demo/countdown.py 2027-04-15
```

</details>

- [ ] **Done when:** Dates are in your calendar.

## 🟦 Mission 2: Booking check (15 min)

**Goal:** Read the official booking and ID rules.

<details><summary>💡 Hint</summary>

comptia.org.

</details>

<details><summary>⌨️ Commands</summary>

**Browser**

```bash
comptia.org
```

</details>

- [ ] **Done when:** You know what to bring.

## 🟪 Mission 3: Final mock (45 min)

**Goal:** Exam conditions.

<details><summary>💡 Hint</summary>

Week 24 mock.

</details>

<details><summary>⌨️ Commands</summary>

**Browser**

```bash
open ../week-24-security-plus-review/mock-exam.html
```

</details>

- [ ] **Done when:** Score noted.

## 🟫 Mission 4: One page (20 min)

**Goal:** Put your weakest ten facts on one page.

<details><summary>💡 Hint</summary>

From the error log.

</details>

<details><summary>⌨️ Commands</summary>

**Paper**

```bash
fact : why
```

</details>

- [ ] **Done when:** It fits one page.

## 🟥 Mission 5: Rest (10 min)

**Goal:** Plan the evening before.

<details><summary>💡 Hint</summary>

No screens late.

</details>

<details><summary>⌨️ Commands</summary>

**Calendar**

```bash
sleep time
```

</details>

- [ ] **Done when:** Written down.

## 🟨 Mission 6: Lessons note (15 min)

**Goal:** After the exam, write it up.

<details><summary>💡 Hint</summary>

Use notes.md.

</details>

<details><summary>⌨️ Commands</summary>

**notes.md**

```bash
what helped, what to change
```

</details>

- [ ] **Done when:** Committed to the repo.

## 🏁 Boss level: share it (20 min)

Write a short note for the next learner: three things that helped.

- [ ] Done

## My notes / blockers

-
