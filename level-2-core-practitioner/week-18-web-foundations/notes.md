# Week 18 · HTTP, cookies and sessions: my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### What the server can trust


### My cookie flags and why


### What broke / gotchas (mine)


### Follow-ups / questions for next week


---

# Glossary: abbreviations and keywords

| Term | Meaning |
|---|---|
| **cookie** | value the browser returns |
| **session** | server memory of a login |
| **origin** | scheme, host, port |
| **proxy** | go-between you control |

# Reference

```bash
source ~/venv-weblab/bin/activate
cd demo
uvicorn app:app --host 127.0.0.1 --port 8018
python3 -B test_app.py
```
