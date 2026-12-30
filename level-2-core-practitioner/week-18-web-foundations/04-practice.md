# Week 18 · Practice: six missions

> [!CAUTION]
> Use only your own isolated lab (`192.168.56.0/24`) or the sample files.

```mermaid
flowchart LR
  M1["1. Read one exchange<br/>5 min"]
  M2["2. Pretend<br/>5 min"]
  M3["3. Carry the ticket<br/>10 min"]
  M4["4. Spot the weak cookie<br/>10 min"]
  M5["5. Proxy it<br/>20 min"]
  M6["6. Fix one yourself<br/>10 min"]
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

## 🟩 Mission 1: Read one exchange (5 min)

**Goal:** Show the status line and every header of the home page.

<details><summary>💡 Hint</summary>

One curl flag.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 2**

```bash
curl -si http://127.0.0.1:8018/
```

</details>

- [ ] **Done when:** You can point at status, header and body.

## 🟦 Mission 2: Pretend (5 min)

**Goal:** Make the server believe you are a toaster.

<details><summary>💡 Hint</summary>

A header you control.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 2**

```bash
curl -s -A 'Toaster' http://127.0.0.1:8018/echo
```

</details>

- [ ] **Done when:** The answer shows your made-up name.

## 🟪 Mission 3: Carry the ticket (10 min)

**Goal:** Log in, save the cookie, call /me.

<details><summary>💡 Hint</summary>

-c saves, -b sends.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 2**

```bash
curl -s -c /tmp/jar.txt -X POST http://127.0.0.1:8018/safe/login
```

**Terminal 2**

```bash
curl -s -b /tmp/jar.txt http://127.0.0.1:8018/me
```

</details>

- [ ] **Done when:** /me names you.

## 🟫 Mission 4: Spot the weak cookie (10 min)

**Goal:** Compare both logins and list the missing flags.

<details><summary>💡 Hint</summary>

grep the Set-Cookie line.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 2**

```bash
curl -si -X POST http://127.0.0.1:8018/vuln/login | grep -i set-cookie
```

**Terminal 2**

```bash
curl -si -X POST http://127.0.0.1:8018/safe/login | grep -i set-cookie
```

</details>

- [ ] **Done when:** You named three flags and what each stops.

## 🟥 Mission 5: Proxy it (20 min)

**Goal:** Install Burp Suite Community, browse Juice Shop through it and read one login request.

<details><summary>💡 Hint</summary>

Use Burp's built-in browser.

</details>

<details><summary>⌨️ Commands</summary>

**Terminal 1**

```bash
docker run --rm -p 127.0.0.1:3000:3000 bkimminich/juice-shop
```

**Burp**

```bash
Proxy tab, Open browser, visit http://127.0.0.1:3000
```

</details>

- [ ] **Done when:** You found the request in HTTP history.

## 🟨 Mission 6: Fix one yourself (10 min)

**Goal:** Add Max-Age to the vulnerable cookie in app.py and test.

<details><summary>💡 Hint</summary>

set_cookie takes max_age.

</details>

<details><summary>⌨️ Commands</summary>

**demo folder**

```bash
nano app.py
```

**Terminal 2**

```bash
curl -si -X POST http://127.0.0.1:8018/vuln/login | grep -i set-cookie
```

</details>

- [ ] **Done when:** Max-Age appears.

## 🏁 Boss level: teach it (20 min)

Draw login, cookie, next request for someone else, and say what each flag stops.

- [ ] Done

## My notes / blockers

-
