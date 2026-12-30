# Week 2 · Threat modelling — Lab

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> [!IMPORTANT]
> **Start clean, even if you jumped straight to this week.**
> **You need:** A desktop app or Docker for Threat Dragon; Python. Nothing from earlier weeks.
> From the repo folder, list leftovers from any week, then remove them:
> ```bash
> bash tools/lab-reset.sh          # lists only
> bash tools/lab-reset.sh --yes    # removes what was listed
> ```

> Model **NetMind AI's** write-back loop two ways — visually in **Threat Dragon**, then as-code in **pytm** — decompose the key attack goal into an **attack tree**, and finish by mapping each top threat to a **mitigation + detection** and proving which of NetMind's controls actually hold.
>
> This is a *paper* lab in the best sense: no exploits, no live targets. The "system under test" is NetMind's design. Everything runs in your WSL Ubuntu.

![NetMind write-back DFD with trust boundaries](img/netmind-dfd.svg)

---

## Install everything up front (one time)

Per our standing rule, all tool installs happen before the lab, not inline. Work in the repo folder:

```bash
cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-1-foundations/week-02-threat-modelling/threat-model
bash setup.sh
```
> Run it with `bash setup.sh`, not `./setup.sh` — the repo lives on a Windows-synced tree where the Unix execute bit is stripped, so `bash` (which doesn't need it) is the reliable way. (Your `sync-from-windows.sh` also re-arms `+x` on every `.sh` after a sync, so `./setup.sh` works too once you've synced.)

`setup.sh` installs the toolchain and smoke-tests it. What each piece is for:

- **`graphviz`** — provides `dot`, which turns pytm's DFD description into a PNG. Required for the diagram.
- **`default-jre` + `plantuml.jar`** — Java + PlantUML, only needed for pytm's optional *sequence* diagram (`--seq`). The DFD doesn't need them.
- **`pandoc`** — converts pytm's Markdown threat report into HTML. Optional but nice.
- **`python3-venv` + `pytm`** — the threat-model-as-code framework, installed into a local `.venv` so it never pollutes your system Python.

For **Threat Dragon** (the visual tool, Part A) install the desktop app on Windows — it's the simplest path and saves models as plain `.json` you can commit:

- Download the installer from the OWASP Threat Dragon releases (v2.4+), install, open it. No login or OAuth is needed for the desktop app — it reads and writes model files on your local disk.
- *Alternative (optional):* the web version runs in Docker — `docker run -d -p 8080:3000 threatdragon/threatdragon:v2` then open `http://localhost:8080` — but saving to GitHub there wants OAuth, so for a local lab the desktop app is less friction.

---

## Part A — Basic (Tue): the NetMind DFD in Threat Dragon

**Goal:** turn the NetMind architecture into a data-flow diagram with explicit trust boundaries — the threat model's first question, "what are we building?"

> **Shortcut — import the ready-made model.** A complete model lives in this folder: `threat-model/netmind.td.json` (13 elements, the flows, 3 trust boundaries, and 9 seed STRIDE threats). In Threat Dragon: **Open existing threat model → netmind.td.json**. It was authored in the v1 format, so v2.4 migrates it on open (a one-time prompt) — then **Save** to store it as v2. If you import it, your Tuesday exercise shifts from *drawing* to **reviewing and extending**: check it against NetMind's real `component-diagram.md`, add the flow(s) or threat(s) I missed, and move the boundaries if you'd draw them differently. (Draw AstroLearn from scratch on Wednesday for the from-zero rep.)
>
> Prefer to build it yourself? Follow the steps below instead — that's the deeper rep.

1. Open Threat Dragon → **Create a new threat model** → name it `NetMind write-back loop`. Fill the author/description, then **Add a new diagram → Data-Flow Diagram**.
2. From the stencil on the left, place the elements. Use the shapes from the theory file:
   - **Actors** (rectangles): `Network operator / approver`, and (optional) `External LLM API` if you ever enable Groq/Gemini.
   - **Processes** (circles): `gnmic`, `Anomaly detector`, `Diagnosis assistant`, `Diagnosis LLM (Ollama)`, `Remediation proposer`, `Security gate`, `Config-push executor`.
   - **Stores** (two lines): `Prometheus`, `Chroma (RAG)`, `telemetry.jsonl`, `Audit log`.
   - **The device** `SR Linux (srl1/srl2)` — model it as a store/entity at the edge of the device plane.
3. Connect them with **data-flow arrows**, in pipeline order: `SRL → gnmic → Prometheus → Anomaly detector → Diagnosis assistant` (which also reaches `Chroma`, `Prometheus`, `Ollama`) `→ Remediation proposer → Security gate → Config-push executor → SRL`. Add the `Approver → Security gate` arrow and both `Security gate → Audit log` / `Executor → Audit log` arrows.
4. **Draw the trust boundaries** — the whole point. Drop a **Trust Boundary** (dashed curve) around each zone, so every arrow that crosses one is visible:
   - around the **AI layer** (anomaly detector, Chroma, Ollama, diagnosis, proposer) — label it *"AI layer — untrusted"*.
   - between the AI layer and the executor, cutting across the `Security gate` — the **human approval gate**, your load-bearing boundary.
   - around the **device management plane** (`:57400`).
   - around **External / Internet** (the approver and any external LLM).
5. For two or three elements, open the **Threats** panel and add a threat by hand using **STRIDE** (Threat Dragon has a STRIDE generator per element). Do the `Security gate`, the `Chroma` store, and the `SRL → gnmic` flow. Don't try to be exhaustive here — the point of Part A is to *see* the system and feel where the boundaries fall.
6. **Save** the model (`File → Save`) into the repo as `threat-model/netmind.td.json` and commit it. That JSON is your version-controlled visual model.

**What "good" looks like:** every arrow that crosses a dashed boundary is one you can explain — what authenticates it, what it carries, what happens if it's forged or read. The arrow you *can't* explain is the threat you just found.

---

## Part B — Intermediate (Wed): the same model as code (pytm)

**Goal:** rebuild the model in Python so it lives in git, diffs on every change, and regenerates a STRIDE report automatically. This is the automation-spine win — a threat model that can't rot because it's checked on every commit.

The model is already written for you: `threat-model/netmind_tm.py`. Read it top to bottom first — it's the same DFD you just drew, expressed as `Boundary`, `Actor`, `Server`, `Datastore`, and `Dataflow` objects, with each flow tagged with its protocol, data, and port.

Activate the venv and generate both artifacts:

```bash
cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-1-foundations/week-02-threat-modelling/threat-model
. .venv/bin/activate
mkdir -p out

# 1) the data-flow diagram, rendered by graphviz
python3 netmind_tm.py --dfd | dot -Tpng -o out/dfd.png

# 2) every threat pytm's library can enumerate for this model
python3 netmind_tm.py --list | head -20

# 3) a full STRIDE-style report (needs a template; a minimal one is fine)
printf '# {tm.name}\n\n{tm.description}\n\n## Findings\n{findings:repeat:\n### {{item.threat_id}} — {{item.description}}\n- **Target:** {{item.target}}\n- **Severity:** {{item.severity}}\n}\n' > out/tpl.md
python3 netmind_tm.py --report out/tpl.md | pandoc -f markdown -t html > out/report.html
```

Open `out/dfd.png` and `out/report.html` (from Windows: they're under the repo, so open them in your file browser).

**The lesson hiding in the report — triage.** pytm will generate *hundreds* of findings (520+ for this model). That is **not** a bug and **not** your threat model — it's a raw candidate list from a generic library (many are CAPEC web-app patterns that don't apply to a gRPC/NETCONF pipeline). The actual skill, and the thing that separates an engineer from a tool, is **filtering to the real ones**. Go through and keep only the findings that:

- sit on an element inside or crossing a **trust boundary you care about**, and
- describe something that could **actually happen** given the protocols and controls in place.

You'll end up with a dozen or so that matter. That shortlist, organised by STRIDE, is your real threat model — not the 500-line dump.

### Decode a finding — what `INP09`, `DE04`, `AC01` actually mean

Each threat ID has two parts, and **neither part is a priority**:

- **The letters = the attack _family_** (the mechanism), taken from **CAPEC — the Common Attack Pattern Enumeration and Classification**, a public attack-pattern catalogue maintained by **MITRE**.
- **The number = just a sequence index** inside that family. `INP09` only means "the 9th input-injection pattern in the list" — it is *not* a severity or a rank. `INP34` is not worse than `INP09`.
- **The real meaning is always the full name after the dash.** `INP34 — SOAP Array Overflow` *is* the definition. Forget the code; read the words.

The families that appear in the NetMind report:

| Family | Mechanism (what it means) | Examples in your report |
|---|---|---|
| **INP** | Inject crafted / malformed input | INP09 LDAP Injection, INP10 Parameter Injection, INP21 DTD Injection, INP22 XML Attribute Blowup, INP34 SOAP Array Overflow |
| **AA** | Authentication abuse — impersonation | AA02 Principal Spoof |
| **AC** | Subvert access control / misuse functionality | AC01 Privilege Abuse, AC05 Content Spoofing, AC06 Using Malicious Files, AC09 Functionality Misuse |
| **DE** | Deceptive interactions — read or alter data in transit / in the log | DE01 Interception, DE02 Double Encoding, DE03 Sniffing Attacks, DE04 Audit Log Manipulation |
| **DO** | Denial of service — exhaust a component | DO01 Flooding, DO02 Excessive Allocation |
| **DS** | Discover / collect information (reconnaissance) | DS01 Excavation, DS03 Footprinting, DS06 Data Leak |
| **HA** | Manipulate host resources | HA01 Path Traversal |

### Read the report in the right order — severity is the *last* filter, not the first

`Severity` (Very Low → Very High) is the **library's generic rating of the pattern in the abstract** — it knows nothing about NetMind. `SOAP Array Overflow` can read **High** on a gRPC collector that has no SOAP interface at all. So never sort by severity and start at the top; you'll burn the day on impossible "High" findings. Triage in this order instead:

1. **Possible here?** Given the element's real protocol/tech, could this even happen? (No LDAP anywhere → drop every LDAP Injection.) This one filter kills most of the list.
2. **On a boundary you care about?** Keep what sits on the AI layer, the human-approval gate, the device management plane, or the write-back path.
3. **De-duplicate** — the same code on 9 elements is *one* pattern to consider, not 9 findings.
4. **Only now** use severity, to order the survivors.

What's left — about a dozen findings, each relabelled in STRIDE and pinned to a boundary — is your real threat model. (Those are the seed threats already in `netmind.td.json`.)

**Make it enforce itself (optional, strong for your portfolio):** add a one-line CI job that runs `python3 netmind_tm.py --list` on every push, so a change to the model that introduces a new element is visible in the diff. This is "threat model as code" doing what a diagram on a wiki never can.

---

## Part C — Advanced (Thu): attack tree + ATT&CK mapping

**Goal:** switch from the defender's sweep (STRIDE across everything) to the attacker's chase (one goal, decomposed). Then connect each leaf to a real-world technique.

### Build the attack tree

Pick NetMind's highest-value attacker goal and decompose it. Write it as an indented tree in `threat-model/attack-tree.md` (a picture version is in `img/attack-tree.svg`):

```
GOAL: push a malicious config to a production SR Linux device
├─ OR  make the AI propose a harmful change, then get it approved
│      ├─ AND poison the RAG corpus (Chroma) with a fake "runbook"
│      │       ├─ reach Chroma :8000 REST API (no auth today)
│      │       └─ get the poisoned doc retrieved for a real anomaly
│      └─ OR forge telemetry so a destructive remediation looks correct
│              └─ inject gNMI/metrics the collector trusts
├─ OR  bypass the approval gate entirely
│      ├─ reach the config-push executor directly (skip the gate)
│      └─ OR compromise the approver (phish / steal their session)
└─ OR  abuse the push credential's blast radius
       └─ credential scoped wider than remediation needs
              └─ (NetMind's own finding: local AAA can't scope per-leaf)
```

For each **leaf**, note three things: *how hard* (skill/time), *what it needs* (access/position), and — the payoff — **which NetMind control blocks it**. Then read the tree:

- Every "make the AI lie" branch (poison RAG, forge telemetry) still terminates at the **human approval gate** — a human reads the proposed config and can reject it. **The design holds here**, and you can say exactly why.
- The "bypass the gate" branch is blocked by *default-deny* (nothing executes without an explicit approve) and would require compromising the gate process or the approver — a much higher bar than fooling the LLM.
- The "abuse the credential" branch is the one that **leaks past** your controls: because the AAA can't scope per-leaf, an approved-but-wrong change (or a compromised executor) has more blast radius than it should. **This is the real residual risk** — and it's exactly the gap your README names. The attack tree *proves* the honesty of that finding.

That last point is the whole value of an attack tree: it shows you not where you're strong, but where a path reaches the goal without hitting a control.

### Map the leaves to MITRE ATT&CK

For each leaf, name the technique an analyst would recognise — this is the bridge to detection (Level 3). A few that fit NetMind:

| Attack-tree leaf | ATT&CK tactic → technique | Evidence it would leave |
|---|---|---|
| Poison the RAG corpus (Chroma) | Persistence / *Data Manipulation* (T1565) | unexpected writes to Chroma :8000; new/edited docs with no ingest-pipeline provenance |
| Forge gNMI telemetry | *Adversary-in-the-Middle* (T1557) / *Data Manipulation* (T1565.002) | metrics discontinuities; source that isn't srl1/srl2; gNMI session from an unexpected peer |
| Compromise the approver | *Phishing* (T1566) / *Steal Web Session Cookie* (T1539) | approval from an unusual host/time; impossible-travel on the approver account |
| Reach executor directly | *Valid Accounts* (T1078) / lateral movement | executor invoked without a matching gate decision in the audit log |
| Over-scoped credential abuse | *Valid Accounts* (T1078) + config write | NETCONF edits outside the expected leaf-set; audit entry with a surprising change scope |

Notice the last column — every technique leaves a trace **in exactly the logs NetMind already produces** (the audit log, gNMI session metadata, Chroma access). That's the hand-off to Level 3's detection engineering: a threat model is where detections are born.

---

## Part D — Detect & fix, like a defender (Fri): mitigate, detect, prove

**Goal:** for the top threats, decide the response, and — the step people skip — **prove the control actually holds** by tracing it back through the attack tree.

For each top threat, pick one of four responses and name the concrete control + the detection:

| Threat (STRIDE) | Response | Mitigation (design control) | Detection (what to alert on) |
|---|---|---|---|
| AI proposes a harmful change (**E**) | **mitigate** | human approval gate, default-deny — *already in place* | gate decision missing for any executed change |
| RAG poisoning via Chroma (**T**) | **mitigate** | authenticate + restrict writes to Chroma; provenance on ingested docs | writes to Chroma outside the ingest pipeline |
| Forged telemetry (**S/T**) | **mitigate** | authenticate gNMI targets (per-device certs/creds); pin source | telemetry from a non-allowlisted source |
| Approver compromise (**S**) | **mitigate** | MFA on the approver; short sessions | approval from new host/impossible travel |
| Audit-log tampering (**R**) | **mitigate** | append-only / immutable log — *already in place* | any attempt to open the log for write/truncate |
| Over-scoped push credential (**E**) | **accept + compensate** | per-leaf scoping *not possible* on this AAA → compensate with the gate + audit | NETCONF edits outside the expected leaf-set |

### Validate the model — the blue-team move

A threat model you don't test is a wish. Prove two things:

1. **Each claimed control actually blocks its branch.** Walk the attack tree again: for every path, is there a control on it? The "make the AI lie" paths all hit the gate — good. The "over-scoped credential" path does *not* hit a preventive control; it only has *compensating* ones (gate + audit). Writing that down honestly is the deliverable — it's the difference between "we have least privilege" (false here) and "least privilege isn't achievable on this AAA, so the gate and audit log are load-bearing and must never be weakened" (true, and defensible).
2. **The model matches reality.** Open `component-diagram.md` in the NetMind repo and check your DFD against it — did you miss a flow (e.g. the executor's *verify-against-device-state* read-back)? Add anything missing to both the Threat Dragon model and `netmind_tm.py`, regenerate, and commit. A threat model drifts the moment the system changes; keeping it as code is how you keep it honest.

### Write it up (Sat → your deliverable)

Produce `threat-model/THREAT-MODEL.md`: the DFD (embed `out/dfd.png` or the SVG), the trust boundaries, the filtered STRIDE shortlist, the attack tree, and the mitigation/detection table — ending with the **one honest residual risk** (credential scope) stated plainly. Commit it. This file is the seed of your Level-5 `netmind-secure` capstone, and it's exactly the artifact a hiring manager reads to see you can reason about security, not just name tools.

---

## What you'll have at the end of the week

- A visual threat model (`netmind.td.json`) and an as-code one (`netmind_tm.py`) of NetMind's write-back loop — two views of the same system.
- A generated DFD and a *filtered* STRIDE shortlist (not the 500-line dump).
- An attack tree that proves where your controls hold and names the one place they don't.
- A mitigation + detection table that hands off cleanly to Level 3.
- `THREAT-MODEL.md`, the capstone seed.

You broke it (on paper), found where it bends, and wrote down the fix *and* the honest gap. That honesty — naming the control you don't really have — is what senior review is made of.
