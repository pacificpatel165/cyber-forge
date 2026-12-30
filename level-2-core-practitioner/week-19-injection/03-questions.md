# Week 19 · Questions

> [!TIP]
> **Instant answers and a score:** open [`visual-lesson.html`](visual-lesson.html) in a browser or with VS Code **Live Preview**.

🟩 Basic → 🟦 Medium → 🟪 Advanced. Choose first, then open the key under that level.

## 🟩 Basic

**1. SQL injection happens when...**

- A) input changes the query's meaning
- B) the disk is full
- C) a password is long

**2. The main fix is...**

- A) parameterised queries
- B) longer passwords
- C) a new port

**3. In SQL, -- starts...**

- A) a comment
- B) a loop
- C) a table

**4. Command injection targets...**

- A) the operating system shell
- B) the keyboard
- C) DNS

**5. shell=True means...**

- A) a shell reads the whole string
- B) the app is encrypted
- C) faster code

**Say it aloud**

6. Define injection.
7. Why does the quote matter?
8. Why is a shell risky?

<details><summary>🟩 Show Basic answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | Data is read as code. | 2.4 |
| 2 | **A** | Separate sentence and data. | 4.1 |
| 3 | **A** | The rest is ignored. | 2.4 |
| 4 | **A** | Input reaches a shell. | 2.4 |
| 5 | **A** | Its punctuation becomes active. | 2.4 |

6. Untrusted input is interpreted as part of a command or query.
7. It ends the text early so the rest is read as SQL.
8. It gives punctuation a meaning.

</details>

## 🟦 Medium

**1. Best second layer for a host name field?**

- A) an allow pattern
- B) a bigger server
- C) hide the field

**2. A 500 error after typing a quote suggests...**

- A) input reaches the query unescaped
- B) nothing
- C) a good filter

**3. Why avoid block-lists?**

- A) there are too many ways to write an attack
- B) they are slow to type
- C) they need root

**4. Least privilege for the database means...**

- A) the app account has only the rights it needs
- B) no password
- C) everyone is admin

**5. Which log entry is suspicious?**

- A) many requests containing quotes and OR
- B) one home page view
- C) a logout

**Say it aloud**

6. How does a parameter protect?
7. Validation against parameters?
8. What should an error page show?

<details><summary>🟦 Show Medium answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | Say what is valid. | 4.1 |
| 2 | **A** | The sentence broke. | 4.8 |
| 3 | **A** | Allow what is valid instead. | 4.1 |
| 4 | **A** | It limits the damage. | 4.1 |
| 5 | **A** | Probing leaves patterns. | 4.4 |

6. The driver sends values apart from the query text.
7. Validation narrows input; parameters remove the flaw.
8. Nothing about the query; log the detail.

</details>

## 🟪 Advanced

**1. An ORM (Object-Relational Mapper)...**

- A) helps, but raw string queries can still be injected
- B) removes all risk
- C) is a firewall

**2. Blind injection means...**

- A) the attacker infers answers from behaviour
- B) the database is off
- C) no input exists

**3. A table name from user input should be...**

- A) chosen from a fixed list
- B) passed as a parameter
- C) escaped by hand

**4. Prompt injection is related because...**

- A) instructions and data share one channel
- B) it uses SQL
- C) it needs a shell

**5. A WAF alone is...**

- A) not a fix for the flaw
- B) a complete fix
- C) unrelated

**Say it aloud**

6. How would you test a whole app?
7. Where could injection sit in device management?
8. What detects it at run time?

<details><summary>🟪 Show Advanced answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | Check the raw queries. | 4.1 |
| 2 | **A** | True and false pages or delays leak data. | 2.4 |
| 3 | **A** | Parameters cannot name tables. | 4.1 |
| 4 | **A** | Same root idea. | 2.4 |
| 5 | **A** | Fix the code. | 4.1 |

6. List every input, trace where each goes, review queries and commands, add tests.
7. Device names or parameters placed into CLI (Command Line Interface) commands or XML.
8. Logs of odd characters, database errors and unusual result sizes.

</details>

## 🎯 Security+ (SY0-801) map

| Objective | Topic |
|---|---|
| 2.4 | Vulnerabilities and attack surfaces |
| 4.1 | Hardening and mitigating controls |
| 4.4 | Alerting and monitoring |
| 4.8 | Data sources for investigation |
