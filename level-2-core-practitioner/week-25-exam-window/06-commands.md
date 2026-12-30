# Week 25 · Command sheet: 3 commands, decoded

> Interactive version: [`visual-lesson.html`](visual-lesson.html). Lab use only.

## 🟩 Basic

### 1 · Count the days

**Run in the week folder**

```bash
python3 -B demo/countdown.py 2027-04-15
```

| Part | What it does |
|---|---|
| `2027-04-15` | your date, year-month-day |

<details><summary>Output</summary>

```text
exam 2027-04-15  |  106 days left
  2027-03-18  (28 days before)  full mock, list weak objectives
  2027-04-01  (14 days before)  second mock, fix weak areas
  2027-04-08  ( 7 days before)  third mock under exam conditions
  2027-04-13  ( 2 days before)  light review only, check ID and booking
  2027-04-14  ( 1 days before)  rest, sleep early
```

</details>

## 🟦 Medium

### 2 · See your progress table

**Run in the repo folder**

```bash
grep -E '^\| [12] ' PROGRESS.md
```

| Part | What it does |
|---|---|
| `-E` | pattern search |
| `^\\| [12]` | rows of levels 1 and 2 |

## 🟪 Advanced

### 3 · Count what is still open

**Run in the repo folder**

```bash
grep -c 'In progress' PROGRESS.md
```

| Part | What it does |
|---|---|
| `-c` | count matching lines |

---

Exam length and score are from CompTIA's page, checked 30 December 2026. Check booking and identification rules yourself.
