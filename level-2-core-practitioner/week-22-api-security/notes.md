# Week 22 · API security: my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### How I would test for BOLA


### Routes of mine that need an object check


### What broke / gotchas (mine)


### Follow-ups / questions for next week


---

# Glossary: abbreviations and keywords

| Term | Meaning |
|---|---|
| **BOLA** | others' objects |
| **mass assignment** | unexpected fields accepted |
| **rate limit** | cap on requests |
| **inventory** | known routes |

# Reference

```bash
source ~/venv-weblab/bin/activate
cd demo
uvicorn app:app --host 127.0.0.1 --port 8022
python3 -B test_app.py
```
