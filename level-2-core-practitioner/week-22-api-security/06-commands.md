# Week 22 · Command sheet: 13 commands, decoded

> Interactive version: [`visual-lesson.html`](visual-lesson.html). Lab use only.

## 🟩 Basic

### 1 · Start the app

**Terminal 1, in the week's demo folder**

```bash
uvicorn app:app --host 127.0.0.1 --port 8022
```

| Part | What it does |
|---|---|
| `uvicorn` | the server that runs a FastAPI app |
| `app:app` | file app.py, object app |
| `--host 127.0.0.1` | listen on this machine only. Never 0.0.0.0 for this app |
| `--port` | where it waits |

<details><summary>Output</summary>

```text
INFO:     Uvicorn running on http://127.0.0.1:8022 (Press CTRL+C to quit)
```

</details>

> [!NOTE]
> Caution: the app is deliberately vulnerable. Set up the virtual environment first (02-lab.md).

### 2 · No token

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -w '  [%{http_code}]' http://127.0.0.1:8022/api/vuln/orders/101
```

| Part | What it does |
|---|---|
| `401` | the API does not know you |

<details><summary>Output</summary>

```text
{"detail":"who are you?"}  [401]
```

</details>

### 3 · Your own order

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -H 'Authorization: Bearer alice-token' http://127.0.0.1:8022/api/vuln/orders/101
```

| Part | What it does |
|---|---|
| `Authorization: Bearer` | Alice's lab token |

<details><summary>Output</summary>

```text
{"owner":"alice","item":"router","address":"1 Alice Road"}
```

</details>

### 4 · Someone else's

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -H 'Authorization: Bearer alice-token' http://127.0.0.1:8022/api/vuln/orders/102
```

| Part | What it does |
|---|---|
| `102` | only the number changed |

<details><summary>Output</summary>

```text
{"owner":"bob","item":"switch","address":"2 Bob Street"}
```

</details>

### 5 · With the owner check

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -w '  [%{http_code}]' -H 'Authorization: Bearer alice-token' http://127.0.0.1:8022/api/safe/orders/102
```

| Part | What it does |
|---|---|
| `404` | same answer as for a missing order |

<details><summary>Output</summary>

```text
{"detail":"not found"}  [404]
```

</details>

## 🟦 Medium

### 6 · Too much data

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -H 'Authorization: Bearer alice-token' http://127.0.0.1:8022/api/vuln/me
```

| Part | What it does |
|---|---|
| `password_hash` | should never leave the server |

<details><summary>Output</summary>

```text
{"name":"alice","role":"user","email":"alice@lab.test","password_hash":"demo-hash-a"}
```

</details>

### 7 · Only what is needed

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -H 'Authorization: Bearer alice-token' http://127.0.0.1:8022/api/safe/me
```

| Part | What it does |
|---|---|
| `name, email` | an explicit list |

<details><summary>Output</summary>

```text
{"name":"alice","email":"alice@lab.test"}
```

</details>

### 8 · Extra field refused

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -w '  [%{http_code}]' -X PATCH -H 'Authorization: Bearer alice-token' -H 'Content-Type: application/json' -d '{"email":"a@lab.test","role":"admin"}' http://127.0.0.1:8022/api/safe/me
```

| Part | What it does |
|---|---|
| `-X PATCH` | change part of a record |
| `-d` | JSON body |
| `422` | the body did not match the model |

<details><summary>Output</summary>

```text
{"detail":[{"type":"extra_forbidden","loc":["body","role"],"msg":"Extra inputs are not permitted","input":"admin"}]}  [422]
```

</details>

### 9 · Extra field accepted

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -X PATCH -H 'Authorization: Bearer alice-token' -H 'Content-Type: application/json' -d '{"role":"admin"}' http://127.0.0.1:8022/api/vuln/me
```

| Part | What it does |
|---|---|
| `role` | a field the user should never set |

<details><summary>Output</summary>

```text
{"name":"alice","role":"admin"}
```

</details>

> [!NOTE]
> Restart the app to reset Alice.

## 🟪 Advanced

### 10 · Hit the limit

**Terminal 2, with the lab app running (see Start the app)**

```bash
for i in 1 2 3 4 5 6 7; do curl -s -o /dev/null -w '%{http_code} ' -X POST 'http://127.0.0.1:8022/api/safe/pin?pin=1111'; done
```

| Part | What it does |
|---|---|
| `for ... done` | repeat seven times |
| `-o /dev/null` | throw away the body |
| `429` | too many requests |

<details><summary>Output</summary>

```text
200 200 200 200 200 429 429
```

</details>

### 11 · Read the API's own map

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s http://127.0.0.1:8022/openapi.json | python3 -c 'import sys,json; print("\n".join(sorted(json.load(sys.stdin)["paths"])))'
```

| Part | What it does |
|---|---|
| `openapi.json` | FastAPI publishes its route list |
| `paths` | every address to review |

<details><summary>Output</summary>

```text
/api/safe/me
/api/safe/orders/{oid}
/api/safe/pin
/api/vuln/me
/api/vuln/orders/{oid}
/api/vuln/pin
```

</details>

> [!NOTE]
> Interactive page: /docs. Decide whether production should publish it.

### 12 · Run the proof tests

**In the week folder**

```bash
cd demo && python3 -B test_app.py
```

| Part | What it does |
|---|---|
| `test_app.py` | shows each flaw under /vuln/ and the fix under /safe/ |
| `-B` | do not write cache files |

<details><summary>Output</summary>

```text
PASS vuln API shows Bob's order to Alice
PASS safe API hides it
PASS safe API still shows her own
PASS vuln profile leaks the hash
PASS safe profile does not
PASS safe update refuses role
PASS vuln update accepts role
PASS sixth try is limited
```

</details>

### 13 · crAPI practice platform

**Any machine with Docker**

```bash
git clone https://github.com/OWASP/crAPI
```

| Part | What it does |
|---|---|
| `crAPI` | a deliberately vulnerable API from OWASP with REST and GraphQL |

> [!NOTE]
> Follow its README and check that its ports bind to 127.0.0.1. Not run when this lesson was built.

---

Command outputs were captured from this week's lab app running on 127.0.0.1 where the lesson was built, not on your machine. Random values such as tokens will differ.
