# Week 18 · Command sheet: 14 commands, decoded

> Interactive version: [`visual-lesson.html`](visual-lesson.html). Lab use only.

## 🟩 Basic

### 1 · Start the app

**Terminal 1, in the week's demo folder**

```bash
uvicorn app:app --host 127.0.0.1 --port 8018
```

| Part | What it does |
|---|---|
| `uvicorn` | the server that runs a FastAPI app |
| `app:app` | file app.py, object app |
| `--host 127.0.0.1` | listen on this machine only. Never 0.0.0.0 for this app |
| `--port` | where it waits |

<details><summary>Output</summary>

```text
INFO:     Uvicorn running on http://127.0.0.1:8018 (Press CTRL+C to quit)
```

</details>

> [!NOTE]
> Caution: the app is deliberately vulnerable. Set up the virtual environment first (02-lab.md).

### 2 · See the whole answer

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -si http://127.0.0.1:8018/
```

| Part | What it does |
|---|---|
| `curl` | talk HTTP from the terminal |
| `-s` | hide the progress bar |
| `-i` | include status and headers |

<details><summary>Output</summary>

```text
HTTP/1.1 200 OK
date: Wed, 30 Dec 2026 01:39:39 GMT
server: uvicorn
content-length: 19
content-type: application/json

{"hello":"web lab"}
```

</details>

### 3 · What the server receives

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s 'http://127.0.0.1:8018/echo?x=1'
```

| Part | What it does |
|---|---|
| `?x=1` | query string |
| `quotes` | stop the shell reading ? and & |

<details><summary>Output</summary>

```text
{"method":"GET","path":"/echo","query":{"x":"1"},"user_agent":"curl/8.5.0"}
```

</details>

### 4 · Change who you claim to be

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -A 'Totally-A-Toaster' http://127.0.0.1:8018/echo
```

| Part | What it does |
|---|---|
| `-A` | set the User-Agent header |

<details><summary>Output</summary>

```text
{"method":"GET","path":"/echo","query":{},"user_agent":"Totally-A-Toaster"}
```

</details>

### 5 · Log in and keep the cookie

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -si -c /tmp/jar.txt -X POST http://127.0.0.1:8018/safe/login
```

| Part | What it does |
|---|---|
| `-c jar.txt` | save cookies to a file |
| `-X POST` | use the POST method |

<details><summary>Output</summary>

```text
HTTP/1.1 200 OK
date: Wed, 30 Dec 2026 01:39:39 GMT
server: uvicorn
content-length: 21
content-type: application/json
set-cookie: session=4zdJ85Jgjy_2Cdv1GtUcw5RO_zf7g9y0so_Vc1mJgn8; HttpOnly; Max-Age=900; Path=/; SameSite=strict; Secure

{"logged_in":"alice"}
```

</details>

## 🟦 Medium

### 6 · Use the cookie

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -b /tmp/jar.txt http://127.0.0.1:8018/me
```

| Part | What it does |
|---|---|
| `-b jar.txt` | send saved cookies |

<details><summary>Output</summary>

```text
{"you_are":"alice"}
```

</details>

### 7 · Try a made-up ticket

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -w '  [%{http_code}]' -b 'session=guess' http://127.0.0.1:8018/me
```

| Part | What it does |
|---|---|
| `-b 'name=value'` | send a cookie you typed |
| `-w` | print the status code after the body |

<details><summary>Output</summary>

```text
{"detail":"no valid session"}  [401]
```

</details>

### 8 · A weak cookie

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -si -X POST http://127.0.0.1:8018/vuln/login | grep -i set-cookie
```

| Part | What it does |
|---|---|
| `grep -i` | keep matching lines, any letter case |

<details><summary>Output</summary>

```text
set-cookie: session=uY3nkTmmsLj7-oOhL-nGex0avFWG7cEmV1vdniQciec; Path=/
```

</details>

### 9 · A strong cookie

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -si -X POST http://127.0.0.1:8018/safe/login | grep -i set-cookie
```

| Part | What it does |
|---|---|
| `HttpOnly` | no script access |
| `Secure` | HTTPS only |
| `SameSite=strict` | not sent from other sites |

<details><summary>Output</summary>

```text
set-cookie: session=M7ohzLmIAUXCLQuHhYu4U40-cCFpucE-3X1_q-RUqJg; HttpOnly; Max-Age=900; Path=/; SameSite=strict; Secure
```

</details>

### 10 · Headers without protection

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -sI -X GET http://127.0.0.1:8018/vuln/page
```

| Part | What it does |
|---|---|
| `-I` | headers only |
| `-X GET` | still use GET |

<details><summary>Output</summary>

```text
HTTP/1.1 200 OK
date: Wed, 30 Dec 2026 01:39:39 GMT
server: uvicorn
content-length: 40
content-type: text/html; charset=utf-8
```

</details>

## 🟪 Advanced

### 11 · Headers with protection

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -sI -X GET http://127.0.0.1:8018/safe/page
```

| Part | What it does |
|---|---|
| `Content-Security-Policy` | which sources a page may load |
| `X-Content-Type-Options` | do not guess file types |
| `X-Frame-Options` | nobody may frame this page |

<details><summary>Output</summary>

```text
HTTP/1.1 200 OK
date: Wed, 30 Dec 2026 01:39:39 GMT
server: uvicorn
content-security-policy: default-src 'self'
x-content-type-options: nosniff
x-frame-options: DENY
referrer-policy: no-referrer
content-length: 37
content-type: text/html; charset=utf-8
```

</details>

### 12 · Refuse a foreign host name

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -w '  [%{http_code}]' -H 'Host: evil.example' http://127.0.0.1:8018/
```

| Part | What it does |
|---|---|
| `-H` | add or replace a header |
| `Host` | which site the client thinks it is calling |

<details><summary>Output</summary>

```text
Invalid host header  [400]
```

</details>

> [!NOTE]
> This check blocks a trick called DNS rebinding.

### 13 · Run the proof tests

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
PASS vuln cookie has no HttpOnly
PASS safe cookie is HttpOnly, Secure, SameSite=strict
PASS made-up session is refused
PASS safe page sends a Content-Security-Policy
PASS foreign host name is refused
```

</details>

### 14 · Run OWASP Juice Shop

**Any machine with Docker**

```bash
docker run --rm -p 127.0.0.1:3000:3000 bkimminich/juice-shop
```

| Part | What it does |
|---|---|
| `--rm` | delete the container when it stops |
| `-p 127.0.0.1:3000:3000` | reachable from this machine only |

> [!NOTE]
> Open http://127.0.0.1:3000. Not run when this lesson was built. OWASP is the Open Worldwide Application Security Project.

---

Command outputs were captured from this week's lab app running on 127.0.0.1 where the lesson was built, not on your machine. Random values such as tokens will differ.
