# Week 19 · Injection: SQL and command: my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### Why parameters work


### Where my own code builds commands


### What broke / gotchas (mine)


### Follow-ups / questions for next week


---

# Glossary: abbreviations and keywords

| Term | Meaning |
|---|---|
| **injection** | input read as code |
| **parameter** | data sent apart |
| **allow-list** | only listed forms |
| **shell** | reads command lines |

# Reference

```bash
source ~/venv-weblab/bin/activate
cd demo
uvicorn app:app --host 127.0.0.1 --port 8019
python3 -B test_app.py
```
