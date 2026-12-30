# Week 21 · Practice: six missions

> [!CAUTION]
> Use only your own isolated lab (`192.168.56.0/24`) or the sample files.

```mermaid
flowchart LR
  M1["1. Read a token<br/>5 min"]
  M2["2. Try the door<br/>5 min"]
  M3["3. Forge it<br/>15 min"]
  M4["4. Fix the weak route<br/>15 min"]
  M5["5. Fixation<br/>10 min"]
  M6["6. Review yours<br/>10 min"]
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

## 🟩 Mission 1: Read a token (5 min)

**Goal:** Decode the claims of a lab token.

<details><summary>💡 Hint</summary>

Second part, base64url.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 2**

```bash
curl -s -X POST http://127.0.0.1:8021/safe/token
```

</details>

- [ ] **Done when:** You listed sub, role and exp.

## 🟦 Mission 2: Try the door (5 min)

**Goal:** Use your user token on the admin route.

<details><summary>💡 Hint</summary>

Authorization header.

</details>

<details><summary>⌨️ Commands</summary>

**demo folder**

```bash
python3 -B test_app.py
```

</details>

- [ ] **Done when:** You know why 403 differs from 401.

## 🟪 Mission 3: Forge it (15 min)

**Goal:** Get admin on /vuln/admin with your own token and fail on /safe/admin.

<details><summary>💡 Hint</summary>

jwt.encode with any key.

</details>

<details><summary>⌨️ Commands</summary>

**Week folder**

```bash
Use the command 'Forge your own' from 06-commands.md
```

</details>

- [ ] **Done when:** One 200, one 401.

## 🟫 Mission 4: Fix the weak route (15 min)

**Goal:** Make /vuln/admin verify properly and watch a test change.

<details><summary>💡 Hint</summary>

Copy safe_admin.

</details>

<details><summary>⌨️ Commands</summary>

**demo folder**

```bash
nano app.py
```

**demo folder**

```bash
python3 -B test_app.py
```

</details>

- [ ] **Done when:** The forged-token test now FAILS, which proves your fix.

## 🟥 Mission 5: Fixation (10 min)

**Goal:** Show the old id working after weak login and dead after safe login.

<details><summary>💡 Hint</summary>

visit, login, whoami.

</details>

<details><summary>⌨️ Commands</summary>

**demo folder**

```bash
python3 -B test_app.py
```

</details>

- [ ] **Done when:** You drew both flows.

## 🟨 Mission 6: Review yours (10 min)

**Goal:** List where a project of yours decodes tokens or creates sessions.

<details><summary>💡 Hint</summary>

Search for decode and session.

</details>

<details><summary>⌨️ Commands</summary>

**Your project**

```bash
grep -rnE 'jwt\.decode|session_id' .
```

</details>

- [ ] **Done when:** Each place has a verdict.

## 🏁 Boss level: teach it (20 min)

Explain signed against encrypted, then session against token, with one failure of each.

- [ ] Done

## My notes / blockers

-
