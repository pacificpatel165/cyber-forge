# Week 20 · Practice: six missions

> [!CAUTION]
> Use only your own isolated lab (`192.168.56.0/24`) or the sample files.

```mermaid
flowchart LR
  M1["1. Find the echo<br/>5 min"]
  M2["2. See it in a browser<br/>5 min"]
  M3["3. Forge a transfer<br/>10 min"]
  M4["4. Stop it<br/>10 min"]
  M5["5. Reach inside<br/>10 min"]
  M6["6. Extend the allow-list<br/>15 min"]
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

## 🟩 Mission 1: Find the echo (5 min)

**Goal:** Show whether your tag survives.

<details><summary>💡 Hint</summary>

Use a bold tag.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 2**

```bash
curl -sG http://127.0.0.1:8020/vuln/hello --data-urlencode 'name=<b>hi</b>'
```

</details>

- [ ] **Done when:** You can explain why this matters.

## 🟦 Mission 2: See it in a browser (5 min)

**Goal:** Open both hello pages in your browser with a bold tag.

<details><summary>💡 Hint</summary>

Put the tag after ?name=

</details>

<details><summary>⌨️ Commands</summary>

**Browser**

```bash
http://127.0.0.1:8020/vuln/hello?name=<b>hi</b>
```

**Browser**

```bash
http://127.0.0.1:8020/safe/hello?name=<b>hi</b>
```

</details>

- [ ] **Done when:** One shows bold, one shows the brackets.

## 🟪 Mission 3: Forge a transfer (10 min)

**Goal:** Move money with the cookie alone.

<details><summary>💡 Hint</summary>

Log in, then post.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 2**

```bash
curl -s -c /tmp/jar20.txt -X POST http://127.0.0.1:8020/login
```

**Terminal 2**

```bash
curl -s -b /tmp/jar20.txt -d amount=10 http://127.0.0.1:8020/vuln/transfer
```

</details>

- [ ] **Done when:** The balance drops.

## 🟫 Mission 4: Stop it (10 min)

**Goal:** Get 403 without the token and 200 with it.

<details><summary>💡 Hint</summary>

The token came back at login.

</details>

<details><summary>⌨️ Commands</summary>

**demo folder**

```bash
python3 -B test_app.py
```

</details>

- [ ] **Done when:** Both results explained.

## 🟥 Mission 5: Reach inside (10 min)

**Goal:** Read the internal page through the server.

<details><summary>💡 Hint</summary>

Change the path.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 2**

```bash
curl -sG http://127.0.0.1:8020/vuln/fetch -H 'X-Lab: yes' --data-urlencode url=http://127.0.0.1:9020/admin
```

</details>

- [ ] **Done when:** You saw the internal text.

## 🟨 Mission 6: Extend the allow-list (15 min)

**Goal:** Add a safe 'health' target and a test.

<details><summary>💡 Hint</summary>

One dictionary line.

</details>

<details><summary>⌨️ Commands</summary>

**demo folder**

```bash
nano app.py test_app.py
```

**demo folder**

```bash
python3 -B test_app.py
```

</details>

- [ ] **Done when:** Your test passes.

## 🏁 Boss level: teach it (20 min)

For each of the three, name who is fooled, what is borrowed and the main fix.

- [ ] Done

## My notes / blockers

-
