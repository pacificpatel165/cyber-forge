# Week 21 · Authentication and session flaws: my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### What a verifier must check


### Sessions or tokens for my project


### What broke / gotchas (mine)


### Follow-ups / questions for next week


---

# Glossary: abbreviations and keywords

| Term | Meaning |
|---|---|
| **JWT** | signed claims |
| **fixation** | planted session id |
| **revoke** | cancel early |
| **MFA** | two kinds of proof |

# Reference

```bash
source ~/venv-weblab/bin/activate
cd demo
uvicorn app:app --host 127.0.0.1 --port 8021
python3 -B test_app.py
```
