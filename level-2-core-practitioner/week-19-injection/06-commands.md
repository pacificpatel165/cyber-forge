# Week 19 · Command sheet: 13 commands, decoded

> Interactive version: [`visual-lesson.html`](visual-lesson.html). Lab use only.

## 🟩 Basic

### 1 · Start the app

**Terminal 1, in the week's demo folder**

```bash
uvicorn app:app --host 127.0.0.1 --port 8019
```

| Part | What it does |
|---|---|
| `uvicorn` | the server that runs a FastAPI app |
| `app:app` | file app.py, object app |
| `--host 127.0.0.1` | listen on this machine only. Never 0.0.0.0 for this app |
| `--port` | where it waits |

<details><summary>Output</summary>

```text
INFO:     Uvicorn running on http://127.0.0.1:8019 (Press CTRL+C to quit)
```

</details>

> [!NOTE]
> Caution: the app is deliberately vulnerable. Set up the virtual environment first (02-lab.md).

### 2 · Normal search

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -sG http://127.0.0.1:8019/vuln/users --data-urlencode 'name=alice'
```

| Part | What it does |
|---|---|
| `-G` | send the data in the query string |
| `--data-urlencode` | encode spaces and quotes safely |

<details><summary>Output</summary>

```text
{"sql":"SELECT name, role FROM users WHERE name = 'alice'","rows":[["alice","user"]]}
```

</details>

### 3 · Break the quoting

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -sG http://127.0.0.1:8019/vuln/users --data-urlencode "name='" -w '  [%{http_code}]'
```

| Part | What it does |
|---|---|
| `'` | one quote unbalances the sentence |
| `500` | an error that hints at injection |

<details><summary>Output</summary>

```text
Internal Server Error  [500]
```

</details>

### 4 · Always true

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -sG http://127.0.0.1:8019/vuln/users --data-urlencode "name=x' OR '1'='1"
```

| Part | What it does |
|---|---|
| `OR '1'='1'` | a condition that is true for every row |

<details><summary>Output</summary>

```text
{"sql":"SELECT name, role FROM users WHERE name = 'x' OR '1'='1'","rows":[["alice","user"],["bob","user"],["admin","admin"]]}
```

</details>

### 5 · The same against the fix

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -sG http://127.0.0.1:8019/safe/users --data-urlencode "name=x' OR '1'='1"
```

| Part | What it does |
|---|---|
| `?` | placeholder filled by the database driver |

<details><summary>Output</summary>

```text
{"sql":"SELECT name, role FROM users WHERE name = ?","rows":[]}
```

</details>

## 🟦 Medium

### 6 · Comment out the password

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -X POST "http://127.0.0.1:8019/vuln/login?name=admin'%20--&password=x"
```

| Part | What it does |
|---|---|
| `%20` | an encoded space |
| `--` | SQL comment |

<details><summary>Output</summary>

```text
{"logged_in":["admin","admin"]}
```

</details>

### 7 · Refused by the fix

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -s -X POST "http://127.0.0.1:8019/safe/login?name=admin'%20--&password=x"
```

| Part | What it does |
|---|---|
| `null` | no user matched |

<details><summary>Output</summary>

```text
{"logged_in":null}
```

</details>

### 8 · A second command

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -sG http://127.0.0.1:8019/vuln/lookup -H 'X-Lab: yes' --data-urlencode 'host=a; id -un'
```

| Part | What it does |
|---|---|
| `-H 'X-Lab: yes'` | the lab's guard header |
| `;` | end one command, start the next |
| `id -un` | print the user name |

<details><summary>Output</summary>

```text
{"output":"looking up a\nroot\n"}
```

</details>

### 9 · Without the guard header

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -sG http://127.0.0.1:8019/vuln/lookup --data-urlencode 'host=a' -w '  [%{http_code}]'
```

| Part | What it does |
|---|---|
| `403` | another website in your browser cannot drive this route |

<details><summary>Output</summary>

```text
{"detail":"add the header  X-Lab: yes"}  [403]
```

</details>

### 10 · The fix refuses

**Terminal 2, with the lab app running (see Start the app)**

```bash
curl -sG http://127.0.0.1:8019/safe/lookup -H 'X-Lab: yes' --data-urlencode 'host=a; id -un' -w '  [%{http_code}]'
```

| Part | What it does |
|---|---|
| `400` | failed the allow pattern |

<details><summary>Output</summary>

```text
{"detail":"not a host name"}  [400]
```

</details>

## 🟪 Advanced

### 11 · Find glued queries in code

**In the week folder**

```bash
grep -nE 'f"(SELECT|INSERT|UPDATE|DELETE)|shell=True' demo/app.py
```

| Part | What it does |
|---|---|
| `-n` | line numbers |
| `-E` | extended pattern |
| `f"SELECT` | a query built with text formatting |

<details><summary>Output</summary>

```text
32:    sql = f"SELECT name, role FROM users WHERE name = '{name}'"          # text glued into the query
42:    row = db.execute(f"SELECT name, role FROM users WHERE name='{name}' AND password='{password}'").fetchone()
52:    out = subprocess.run(f"echo looking up {host}", shell=True, capture_output=True, text=True, timeout=3)
```

</details>

### 12 · Static analysis

**In the week folder**

```bash
pip install bandit && bandit -q demo/app.py
```

| Part | What it does |
|---|---|
| `bandit` | reads Python for risky patterns |
| `-q` | findings only |

> [!NOTE]
> Expect warnings about SQL string building and shell=True. Not run when this lesson was built.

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
PASS vuln search leaks every row
PASS safe search returns nothing
PASS vuln login is bypassed
PASS safe login is not
PASS vuln lookup runs a second command
PASS safe lookup refuses it
PASS command route needs the lab header
```

</details>

---

Command outputs were captured from this week's lab app running on 127.0.0.1 where the lesson was built, not on your machine. Random values such as tokens will differ.
