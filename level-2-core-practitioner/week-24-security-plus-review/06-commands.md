# Week 24 · Command sheet: 5 commands, decoded

> Interactive version: [`visual-lesson.html`](visual-lesson.html). Lab use only.

## 🟩 Basic

### 1 · Plan your hours

**Run in the week folder**

```bash
python3 -B demo/study_plan.py 40 70 55 65 60 80
```

| Part | What it does |
|---|---|
| `40` | total study hours |
| `70 55 65 60 80` | your score per domain, 1 to 5 |

<details><summary>Output</summary>

```text
domain                                 weight  score  hours
1 General Security Concepts               16%    70%    5.4
2 Threats, Vulnerabilities, Attacks       24%    55%   12.1
3 Security Architecture                   19%    65%    7.4
4 Security Operations                     27%    60%   12.1
5 Program Management                      14%    80%    3.1
weighted score now: 64%
```

</details>

### 2 · Read all your own notes

**Run in the repo folder**

```bash
grep -c . level-*/week-*/notes.md | head -8
```

| Part | What it does |
|---|---|
| `-c .` | count non-empty lines per file |
| `head -8` | first eight files |

### 3 · Find a topic across weeks

**Run in the repo folder**

```bash
grep -ril 'segmentation' level-*/week-*/01-theory.md
```

| Part | What it does |
|---|---|
| `-r` | search folders |
| `-i` | ignore letter case |
| `-l` | file names only |

## 🟦 Medium

### 4 · Re-run a lab check

**Run in the week 19 demo folder**

```bash
python3 -B test_app.py
```

| Part | What it does |
|---|---|
| `test_app.py` | quick proof that the idea still makes sense to you |

## 🟪 Advanced

### 5 · A plan when one domain is weak

**Run in the week folder**

```bash
python3 -B demo/study_plan.py 30 80 80 80 80 40
```

| Part | What it does |
|---|---|
| `40 in domain 5` | the weak one gets more hours |

<details><summary>Output</summary>

```text
domain                                 weight  score  hours
1 General Security Concepts               16%    80%    3.8
2 Threats, Vulnerabilities, Attacks       24%    80%    5.6
3 Security Architecture                   19%    80%    4.5
4 Security Operations                     27%    80%    6.3
5 Program Management                      14%    40%    9.8
weighted score now: 74%
```

</details>

---

Exam facts and domain weights are from CompTIA's Security+ V8 page, checked 30 December 2026. Practice questions are original and are not real exam questions.
