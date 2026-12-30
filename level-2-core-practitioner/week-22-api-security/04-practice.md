# Week 22 · Practice: six missions

> [!CAUTION]
> Use only your own isolated lab (`192.168.56.0/24`) or the sample files.

```mermaid
flowchart LR
  M1["1. Read a stranger's order<br/>5 min"]
  M2["2. Become admin<br/>10 min"]
  M3["3. Count the tries<br/>5 min"]
  M4["4. Fix BOLA yourself<br/>15 min"]
  M5["5. Map the API<br/>10 min"]
  M6["6. Think in RESTCONF<br/>15 min"]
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

## 🟩 Mission 1: Read a stranger's order (5 min)

**Goal:** Use Alice's token to read order 102.

<details><summary>💡 Hint</summary>

Change one number.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 2**

```bash
curl -s -H 'Authorization: Bearer alice-token' http://127.0.0.1:8022/api/vuln/orders/102
```

</details>

- [ ] **Done when:** You saw Bob's address.

## 🟦 Mission 2: Become admin (10 min)

**Goal:** Change your role on the vulnerable route.

<details><summary>💡 Hint</summary>

PATCH with a JSON body.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 2**

```bash
curl -s -X PATCH -H 'Authorization: Bearer alice-token' -H 'Content-Type: application/json' -d '{"role":"admin"}' http://127.0.0.1:8022/api/vuln/me
```

</details>

- [ ] **Done when:** The answer says admin.

## 🟪 Mission 3: Count the tries (5 min)

**Goal:** Find the request at which the safe PIN route stops you.

<details><summary>💡 Hint</summary>

Loop and print codes.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 2**

```bash
for i in $(seq 7); do curl -s -o /dev/null -w '%{http_code} ' -X POST 'http://127.0.0.1:8022/api/safe/pin?pin=1111'; done
```

</details>

- [ ] **Done when:** Five 200s, then 429.

## 🟫 Mission 4: Fix BOLA yourself (15 min)

**Goal:** Add the owner check to vuln_order and run the tests.

<details><summary>💡 Hint</summary>

One if line.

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

- [ ] **Done when:** The first test now FAILS: your fix closed the hole.

## 🟥 Mission 5: Map the API (10 min)

**Goal:** List every route and mark which need an object check.

<details><summary>💡 Hint</summary>

openapi.json.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 2**

```bash
curl -s http://127.0.0.1:8022/openapi.json
```

</details>

- [ ] **Done when:** A table of route, who, which object.

## 🟨 Mission 6: Think in RESTCONF (15 min)

**Goal:** Take one data tree you know and name the object, field and rate checks it needs.

<details><summary>💡 Hint</summary>

NACM answers part of it.

</details>

<details><summary>⌨️ Commands</summary>

**Paper**

```bash
resource : who : read fields : write fields : limit
```

</details>

- [ ] **Done when:** No row says 'anyone'.

## 🏁 Boss level: teach it (20 min)

Explain why hiding a button in the screen does not protect an API.

- [ ] Done

## My notes / blockers

-
