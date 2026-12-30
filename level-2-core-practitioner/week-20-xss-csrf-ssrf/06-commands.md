# Week 20 · Command sheet: 13 commands, decoded

> Interactive version: [`visual-lesson.html`](visual-lesson.html). Lab use only.

## 🟩 Basic

### 1 · Start the app

**Terminal 1, in the week's demo folder**

```bash
uvicorn app:app --host 127.0.0.1 --port 8020
```

| Part | What it does |
|---|---|
| `uvicorn` | the server that runs a FastAPI app |
| `app:app` | file app.py, object app |
| `--host 127.0.0.1` | listen on this machine only. Never 0.0.0.0 for this app |
| `--port` | where it waits |

<details><summary>Output</summary>

```text
INFO:     Uvicorn running on http://127.0.0.1:8020 (Press CTRL+C to quit)
```

</details>

> [!NOTE]
> Caution: the app is deliberately vulnerable. Set up the virtual environment first (02-lab.md).

### 2 · Echo a harmless tag

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -sG http://127.0.0.1:8020/vuln/hello --data-urlencode 'name=<b>bold</b>'
```

| Part | What it does |
|---|---|
| `<b>` | a harmless marker: if it survives, markup is not escaped |

<details><summary>Output</summary>

```text
<h1>Hello <b>bold</b></h1>
```

</details>

### 3 · The escaped version

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -sG http://127.0.0.1:8020/safe/hello --data-urlencode 'name=<b>bold</b>'
```

| Part | What it does |
|---|---|
| `&lt; &gt;` | how < and > are written as text |

<details><summary>Output</summary>

```text
<h1>Hello &lt;b&gt;bold&lt;/b&gt;</h1>
```

</details>

### 4 · Log in

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -c /tmp/jar20.txt -X POST http://127.0.0.1:8020/login
```

| Part | What it does |
|---|---|
| `-c` | save the cookie |
| `csrf_token` | returned to your own page |

<details><summary>Output</summary>

```text
{"csrf_token":"opidd57UbplxetJnoO9LOD-5c7EKGD0V","balance":100}
```

</details>

## 🟦 Medium

### 5 · Forged transfer works

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -b /tmp/jar20.txt -d amount=10 http://127.0.0.1:8020/vuln/transfer
```

| Part | What it does |
|---|---|
| `-b` | send the cookie, as a browser would |
| `-d` | form data |

<details><summary>Output</summary>

```text
{"balance":90}
```

</details>

### 6 · Safe route without token

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -b /tmp/jar20.txt -d amount=10 -w '  [%{http_code}]' http://127.0.0.1:8020/safe/transfer
```

| Part | What it does |
|---|---|
| `403` | no proof of intention |

<details><summary>Output</summary>

```text
{"detail":"missing or wrong CSRF token"}  [403]
```

</details>

### 7 · Safe route with token

**Terminal 2, with the lab app running (see Start the app)**

```bash
TOKEN=$(curl -s -c /tmp/jar20.txt -X POST http://127.0.0.1:8020/login | cut -d'"' -f4)
curl -s -b /tmp/jar20.txt -d amount=10 -d csrf_token=$TOKEN http://127.0.0.1:8020/safe/transfer
```

| Part | What it does |
|---|---|
| `TOKEN=$(...)` | keep the output in a variable |
| `cut -d'"' -f4` | take the fourth piece between quotes: the token |

<details><summary>Output</summary>

```text
{"balance":90}
```

</details>

### 8 · A normal fetch

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -sG http://127.0.0.1:8020/vuln/fetch -H 'X-Lab: yes' --data-urlencode url=http://127.0.0.1:9020/status
```

| Part | What it does |
|---|---|
| `url=` | the server will connect there |

<details><summary>Output</summary>

```text
{"body":"status: ok"}
```

</details>

### 9 · Reach the internal page

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -sG http://127.0.0.1:8020/vuln/fetch -H 'X-Lab: yes' --data-urlencode url=http://127.0.0.1:9020/admin
```

| Part | What it does |
|---|---|
| `/admin` | meant for the server's eyes only |

<details><summary>Output</summary>

```text
{"body":"internal-only: demo-db-password=NOT-A-REAL-SECRET"}
```

</details>

## 🟪 Advanced

### 10 · Fixed fetch

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -sG http://127.0.0.1:8020/safe/fetch -H 'X-Lab: yes' --data-urlencode name=status
```

| Part | What it does |
|---|---|
| `name=` | a key in a fixed list |

<details><summary>Output</summary>

```text
{"body":"status: ok"}
```

</details>

### 11 · Fixed fetch refuses

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -sG http://127.0.0.1:8020/safe/fetch -H 'X-Lab: yes' --data-urlencode name=admin -w '  [%{http_code}]'
```

| Part | What it does |
|---|---|
| `400` | not in the list |

<details><summary>Output</summary>

```text
{"detail":"unknown target"}  [400]
```

</details>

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
PASS vuln page returns raw markup
PASS safe page escapes it
PASS vuln transfer needs only the cookie
PASS safe transfer needs the token
PASS safe transfer works with it
PASS vuln fetch reaches the internal page
PASS safe fetch refuses a URL
```

</details>

### 13 · Find risky patterns

**In the week folder**

```bash
grep -nE 'return f"<|opener.open|\{name\}' demo/app.py
```

| Part | What it does |
|---|---|
| `return f"<` | a page built by gluing text |
| `opener.open` | the server makes an outgoing request |

<details><summary>Output</summary>

```text
31:    return f"<h1>Hello {name}</h1>"                                      # input becomes page code
92:    with opener.open(url, timeout=3) as r:
```

</details>

---

Command outputs were captured from this week's lab app running on 127.0.0.1 where the lesson was built, not on your machine. Random values such as tokens will differ.
