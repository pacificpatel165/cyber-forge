# Week 19 · Practice: six missions

> [!CAUTION]
> Use only your own isolated lab (`192.168.56.0/24`) or the sample files.

```mermaid
flowchart LR
  M1["1. Leak the table<br/>5 min"]
  M2["2. Explain the bypass<br/>10 min"]
  M3["3. Second command<br/>10 min"]
  M4["4. Prove the fixes<br/>10 min"]
  M5["5. Write your own fix<br/>20 min"]
  M6["6. Audit your code<br/>15 min"]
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

## 🟩 Mission 1: Leak the table (5 min)

**Goal:** Get all rows from the vulnerable search.

<details><summary>💡 Hint</summary>

Close the quote, then add a true condition.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 2**

```bash
curl -sG http://127.0.0.1:8019/vuln/users --data-urlencode "name=x' OR '1'='1"
```

</details>

- [ ] **Done when:** Three rows.

## 🟦 Mission 2: Explain the bypass (10 min)

**Goal:** Log in as admin without the password and write the final SQL.

<details><summary>💡 Hint</summary>

Two dashes.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 2**

```bash
curl -s -X POST "http://127.0.0.1:8019/vuln/login?name=admin'%20--&password=x"
```

</details>

- [ ] **Done when:** You wrote the query and marked the ignored part.

## 🟪 Mission 3: Second command (10 min)

**Goal:** Make the lookup print the user name.

<details><summary>💡 Hint</summary>

One punctuation mark.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 2**

```bash
curl -sG http://127.0.0.1:8019/vuln/lookup -H 'X-Lab: yes' --data-urlencode 'host=a; id -un'
```

</details>

- [ ] **Done when:** You see your user name.

## 🟫 Mission 4: Prove the fixes (10 min)

**Goal:** Send the same three inputs to /safe/.

<details><summary>💡 Hint</summary>

Change vuln to safe.

</details>

<details><summary>⌨️ Commands</summary>

**demo folder**

```bash
python3 -B test_app.py
```

</details>

- [ ] **Done when:** All lines say PASS.

## 🟥 Mission 5: Write your own fix (20 min)

**Goal:** Add /safe/role?role= using a parameter, and a test for it.

<details><summary>💡 Hint</summary>

Copy safe_users.

</details>

<details><summary>⌨️ Commands</summary>

**demo folder**

```bash
nano app.py
```

**demo folder**

```bash
nano test_app.py
```

**demo folder**

```bash
python3 -B test_app.py
```

</details>

- [ ] **Done when:** Your new test passes.

## 🟨 Mission 6: Audit your code (15 min)

**Goal:** Search a project of yours for queries built from strings.

<details><summary>💡 Hint</summary>

f-strings, + and %.

</details>

<details><summary>⌨️ Commands</summary>

**Your project**

```bash
grep -rnE 'execute\(f|shell=True' .
```

</details>

- [ ] **Done when:** You listed findings or confirmed none.

## 🏁 Boss level: teach it (20 min)

Explain to a developer why escaping by hand is weaker than parameters.

- [ ] Done

## My notes / blockers

-
