# Week 20 · XSS, CSRF and SSRF: my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### XSS, CSRF, SSRF in one line each


### Which defence I would add first


### What broke / gotchas (mine)


### Follow-ups / questions for next week


---

# Glossary: abbreviations and keywords

| Term | Meaning |
|---|---|
| **XSS** | script injection |
| **CSRF** | forged request |
| **SSRF** | server fetches for attacker |
| **escape** | show as text |

# Reference

```bash
source ~/venv-weblab/bin/activate
cd demo
uvicorn app:app --host 127.0.0.1 --port 8020
python3 -B test_app.py
```
