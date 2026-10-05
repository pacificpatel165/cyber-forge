# Week 2 · Threat modelling — my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections (tools, cheat-sheets) are below the line. -->

## My capture

### What I learned (in my own words)


### The four questions (memorised)
1.
2.
3.
4.

### NetMind's trust boundaries (which lines matter, and why)


### The one honest residual risk I found


### What broke / gotchas (mine)


### Follow-ups / questions for next week


---

# Reference

## 1. Toolchain — install once, then per-session

```bash
# one-time install (installs graphviz, java, pandoc, pytm into .venv)
cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-1-foundations/week-02-threat-modelling/threat-model
bash setup.sh          # bash, not ./ — Windows-synced tree strips the exec bit

# every session
. .venv/bin/activate
```
- **Run scripts with `bash x.sh`, not `./x.sh`.** Files synced from Windows land `644` (no exec bit), so `./setup.sh` → *Permission denied*. `bash` doesn't need the bit. (`sync-from-windows.sh` also re-arms `+x` on every `.sh` recursively after a sync, so `./` works post-sync — but `bash` always works.)
- **pytm** = threat-model-as-code (Python). **graphviz/`dot`** renders the DFD. **Java + plantuml.jar** only for `--seq`. **pandoc** turns the Markdown report into HTML.
- **Threat Dragon** = the visual tool. Desktop app (no login, saves `.json` locally) is the easy path; Docker web version `docker run -d -p 8080:3000 threatdragon/threatdragon:v2` needs OAuth to save to GitHub.

## 2. pytm — the commands that matter

```bash
python3 netmind_tm.py --dfd  | dot -Tpng -o out/dfd.png          # data-flow diagram
python3 netmind_tm.py --seq  | java -jar plantuml.jar -tpng -pipe > out/seq.png   # sequence (optional)
python3 netmind_tm.py --list                                     # every threat in the library
python3 netmind_tm.py --report tpl.md | pandoc -f markdown -t html > out/report.html
python3 netmind_tm.py --json out/tm.json                         # dump the model as JSON
```
- Model = Python objects: `Boundary`, `Actor`, `Server`, `Datastore`, `Dataflow` (+ `Process`, `Lambda`, `ExternalEntity`, newer `LLM`).
- Findings are **driven by element attributes** — `isHardened`, `isEncrypted`, `authenticatesSource`, `protocol`, `data`/`classification`. Change an attribute → the report changes. That's the "as code" value.
- **The report is noisy on purpose** (500+ candidate findings from a CAPEC-style library). It's an INPUT. Your threat model = the filtered shortlist (on a boundary you care about + actually possible). Filtering is the skill.

## 3. STRIDE cheat-sheet

| Letter | Threat | Violates | One-liner |
|---|---|---|---|
| S | Spoofing | Authentication | pretend to be someone else |
| T | Tampering | Integrity | change data/code |
| R | Repudiation | Non-repudiation | deny an action, no proof |
| I | Information disclosure | Confidentiality | read what you shouldn't |
| D | Denial of service | Availability | make it unusable |
| E | Elevation of privilege | Authorisation | gain rights you weren't granted |

**STRIDE by element type (why the DFD matters):**
- External entity → **S, R**
- Process → **all six**
- Data store → **T, I, D** (+ **R** if it *is* the audit log)
- Data flow → **T, I, D** (a wire has no identity to spoof, no privilege to elevate)

## 4. DFD — the five elements

| Element | Shape | Is |
|---|---|---|
| External entity | rectangle | actor/system outside your control |
| Process | circle | code that transforms data |
| Data store | two parallel lines | data at rest |
| Data flow | arrow | data in motion |
| Trust boundary | dashed line | where trust level changes |

- Right altitude = **one box per thing that could be separately compromised/mis-scoped.**
- Interrogate **every arrow that crosses a dashed boundary**: what authenticates it, what it carries, what breaks if forged/read/blocked.
- Trust boundary = security zone. Management-plane vs data-plane and NETCONF **NACM** are trust boundaries you already design with.

## 5. Attack trees

- Root = attacker **goal**. Decompose into **OR** (any child works) and **AND** (all children needed) nodes. Leaves = concrete actions.
- For each leaf: how hard · what access · **which control blocks it**.
- The payoff: a path that reaches the goal **without hitting a control** = your real residual risk.
- STRIDE = breadth (did I miss a category?). Attack tree = depth (can a path actually chain to the goal?). Use both.

## 6. NetMind — the model in one place

Pipeline: `SRL (gNMI) → gnmic → Prometheus → anomaly detector → diagnosis assistant (Chroma RAG + PromQL + Ollama LLM) → remediation proposer → 🔒 security gate (human approval, default-deny, immutable audit log) → config-push executor → SRL (NETCONF/JSON-RPC)`.

Boundaries that matter: **AI layer (untrusted)** · **human approval gate (load-bearing)** · **device management plane :57400** · **External/Internet** (approver, optional external LLM) · **CI/supply-chain** (ghcr.io, self-hosted runner).

The honest finding: local AAA **can't scope the push credential per-leaf**, so least-privilege (an **E** threat) is only partly mitigated → the **gate + immutable audit log are load-bearing compensating controls** and must never be weakened. Naming that gap > pretending you have the control.

## 7. Map threats to detection (hand-off to Level 3)

Each STRIDE threat → ATT&CK technique → evidence in logs:
- RAG poisoning (T) → *Data Manipulation (T1565)* → writes to Chroma outside the ingest pipeline.
- Forged telemetry (S/T) → *AiTM (T1557)* → telemetry from a non-allowlisted source.
- Approver compromise (S) → *Phishing (T1566)/Session theft (T1539)* → approval from new host/impossible travel.
- Executor reached directly (E) → *Valid Accounts (T1078)* → execution with no matching gate decision in the audit log.
- Over-scoped credential (E) → config write → NETCONF edits outside the expected leaf-set.

## 8. Gotchas

| Symptom | Cause | Fix |
|---|---|---|
| pytm `--dfd` prints text, no image | `--dfd` emits Graphviz *source*; you must pipe to `dot` | `... --dfd \| dot -Tpng -o out/dfd.png` |
| `dot: command not found` | graphviz not installed | `sudo apt install -y graphviz` (in `setup.sh`) |
| `--report` errors / empty | needs a template file | pass a template: `--report tpl.md` (minimal one in 02-lab.md) |
| 500+ findings, overwhelming | pytm's library is broad by design | **filter** to boundary-crossing + actually-possible; that shortlist IS the model |
| `--seq` fails | no Java/plantuml.jar | only needed for sequence diagrams; `apt install default-jre` + grab plantuml.jar, or skip |
| Threat Dragon web won't save | Docker web version wants GitHub OAuth | use the **desktop app** (saves local `.json`, no login) |
