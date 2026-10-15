# Week 2 · Threat modelling — Practice

> Time: ~45–60 min. The drills use **AstroLearn-AI** as a fresh target — do them **without** copying the NetMind lab. A second system makes the method stick, and AstroLearn's threats are *deliberately different* from NetMind's, which is the point.

---

## Contents

- [Why AstroLearn is a good contrast to NetMind](#why-astrolearn-is-a-good-contrast-to-netmind)
- [Drill 1 — DFD + trust boundaries, from memory (target: 15 min)](#drill-1--dfd--trust-boundaries-from-memory-target-15-min)
- [Drill 2 — model it as code (target: 20 min)](#drill-2--model-it-as-code-target-20-min)
- [Drill 3 — attack tree (target: 15 min)](#drill-3--attack-tree-target-15-min)
- [Drill 4 — explain it back (target: 10 min, write in `notes.md`)](#drill-4--explain-it-back-target-10-min-write-in-notesmd)
- [Success criteria for the week](#success-criteria-for-the-week)
- [Optional guided reinforcement (permission-based only)](#optional-guided-reinforcement-permission-based-only)

---

## Why AstroLearn is a good contrast to NetMind

NetMind's danger is the **write-back to infrastructure** — one LLM output can change a router, so the whole model centres on the approval gate. AstroLearn is a **multi-tenant web/API app with user-uploaded RAG** — its danger is **tenant isolation and untrusted user input**, so its model centres on *authorisation between students* and *what a malicious upload can do*. Same method, very different threat shape. If you can model both, you've learned threat modelling, not just NetMind.

**AstroLearn architecture (from your own design — recap, don't re-derive):**
- **Frontend:** SvelteKit (browser) → **FastAPI** backend.
- **DDD domains, isolated behind explicit ports:** *Identity* (auth, roles — student/admin), *Knowledge* (curated Facts by Topic; a Document/Chunk vertical), *AI Intelligence* (LLM calls, embeddings, vector search), *Assessment* (quiz/flashcard generation, caching, no-LLM fallback), *Analytics* (student progress, admin dashboards).
- **Data stores:** PostgreSQL (users, facts, progress), **Qdrant** (vector store), the RAG chatbot's document corpus.
- **External entities:** students, admins, and the **LLM providers (Groq/Gemini)** over the internet.
- **RAG path (the interesting one):** async **document upload** (text/PDF/HTML) via **Celery** → chunk → embed (local sentence-transformers) → store in Qdrant → answer open questions with a confidence guard and a general-knowledge fallback.

---

## Drill 1 — DFD + trust boundaries, from memory (target: 15 min)

On paper or in Threat Dragon, draw AstroLearn's DFD. Don't aim for every function — aim for every **box that could be separately compromised** and every **line where trust changes**.

Prove you found the boundaries that matter:
1. The **browser → FastAPI** edge (unauthenticated internet → your app).
2. The **student ↔ student** authorisation boundary (one tenant's data must not reach another — this is where IDOR/BOLA lives).
3. The **student → admin** privilege boundary.
4. The **upload → Celery → chunk/embed → Qdrant** path — a boundary where **untrusted user content** enters your RAG corpus.
5. The **app → external LLM provider** boundary (data leaves your control over the internet).

**Pass criterion:** you can point at each of the five and say what authenticates the crossing and what breaks if it's forged, read, or skipped.

## Drill 2 — model it as code (target: 20 min)

Copy `threat-model/netmind_tm.py` to `astrolearn_tm.py` and rebuild it for AstroLearn. You're not aiming for completeness — aim to express the five boundaries above and the key flows. A skeleton to fill:

```python
from pytm import TM, Actor, Server, Datastore, Dataflow, Boundary, Data, Classification

tm = TM("AstroLearn-AI")
internet  = Boundary("Internet / browser")
app       = Boundary("FastAPI app (DDD domains)")
data      = Boundary("Data stores")
ai_ext    = Boundary("External LLM providers")

student   = Actor("Student");  student.inBoundary = internet
admin     = Actor("Admin");    admin.inBoundary   = internet
llm       = Server("Groq/Gemini LLM"); llm.inBoundary = ai_ext; llm.isHardened = False

api       = Server("FastAPI backend"); api.inBoundary = app
pg        = Datastore("PostgreSQL (users/facts/progress)"); pg.inBoundary = data
qdrant    = Datastore("Qdrant (vectors)"); qdrant.inBoundary = data
celery    = Server("Celery upload/embed worker"); celery.inBoundary = app

# TODO: add flows — login, quiz request, doc upload, embed->qdrant,
#       LLM call (prompt leaves the boundary), admin analytics read.
# Tag each with protocol, data, and classification. Then:
#   python3 astrolearn_tm.py --dfd | dot -Tpng -o out/astro-dfd.png
```

Generate the DFD and skim the report. **Filter** the raw findings down to the handful that are real for a multi-tenant web app.

## Drill 3 — attack tree (target: 15 min)

Pick **one** goal and build a 3-level attack tree. Good choices (each exercises a different STRIDE letter):

- **"Read another student's progress/answers"** → Elevation of privilege / BOLA-IDOR (the classic multi-tenant flaw).
- **"Poison the RAG so the chatbot gives attacker-chosen answers"** → Tampering, via a malicious document upload.
- **"Make the app leak its LLM prompt/context to me"** → Information disclosure / prompt injection.

For each leaf: how hard, what access it needs, and which control blocks it. For the BOLA goal, the control is **object-level authorisation on every request** (never trust an ID from the client); the evidence is one account reading many other accounts' object IDs.

## Drill 4 — explain it back (target: 10 min, write in `notes.md`)

No notes, in your own words:
- Why are AstroLearn's top threats *different* from NetMind's, given both use an LLM?
- Where is the trust boundary that a **document upload** crosses, and what are two things a malicious upload could try?
- Which single control most reduces multi-tenant risk, and why "validate on the server, never trust the client's ID" is the whole game?

---

## Success criteria for the week

- [ ] NetMind DFD drawn (Threat Dragon) **and** modelled as code (pytm), both committed.
- [ ] You filtered pytm's raw findings to a real STRIDE shortlist (not the 500-line dump).
- [ ] One NetMind attack tree, with the honest residual risk (credential scope) named.
- [ ] AstroLearn modelled from memory, with its own attack tree — and you can say why its threats differ from NetMind's.
- [ ] `THREAT-MODEL.md` written for NetMind — the capstone seed.

## Optional guided reinforcement (permission-based only)

- **OWASP Threat Dragon's own demo models** (bundled with the app) — open one, read how boundaries and threats are laid out.
- **OWASP Juice Shop** (Level 2 target) — not yet, but when you reach it, come back and threat-model it *before* attacking it; predicting the flaws, then finding them, is the loop closing.
- Only ever model/attack systems you own or are given permission to. A threat model is paper — keep it that way until the lab says otherwise.
