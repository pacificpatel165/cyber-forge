# Week 8 · Access control — RBAC, ABAC and NETCONF NACM — Practice

> One sitting, ~30 min. A from-memory drill against the three policy engines, then one optional reading set. Predict each verdict **before** you run it — the point is to think like the decision engine, not to watch it.

## Core drill — from memory, in the container (~25 min)

Start the box, `bash /lab/setup.sh`, `cp -r /lab/demo ~/demo && cd ~/demo`. Now, **without looking at the lab file**, predict the verdict for each, then run it:

1. **RBAC.** *(decide from the role alone.)* Predict `rbac.py alice device:write`, `rbac.py bob device:write`, `rbac.py alice nacm:write`. Say *why* the third is DENY.
2. **ABAC.** *(decide from attributes.)* Run `abac.py`. Point to the two verdicts **RBAC could not have produced**, and say which attribute flipped them.
3. **NACM — data ops.** *(the engine: rule-lists by group, first match, then default.)* Predict `nacm_eval.py alice create /devices/r1`, `nacm_eval.py bob update /devices/r1`, `nacm_eval.py bob read /devices/r1`. Name what decided each (a rule, or a default).
4. **NACM — exec.** Predict `nacm_eval.py alice exec reboot` and `nacm_eval.py bob exec reboot`. Say why `exec` is matched differently from a data write.
5. **NACM — escalation.** Predict `nacm_eval.py alice update /nacm`. Name the rule that denies it and explain why **rule-list order** is what makes it work.
6. **Audit.** Run request 3's monitor-write and request 5 against `--ruleset nacm-weak.json`. Which **one default** and which **missing rule-list** turn both into PERMIT? Give the one-line fix.

> **Done when:** you predicted every NACM verdict correctly and can name the deciding rule or default for each, and you can state the two flaws in `nacm-weak.json`.

<details><summary>Show model answers</summary>

### 1 · RBAC — decide from the role

```bash
python3 rbac.py alice device:write     # ALLOW
python3 rbac.py bob   device:write     # DENY
python3 rbac.py alice nacm:write       # DENY
```
`alice` (operator) has `device:write`; `bob` (monitor) does not. The third is **DENY because `nacm:write` lives only in the `admin` role** — least privilege: an operator configures devices but may not edit the access-control rules. RBAC can only see the role, nothing else.

### 2 · ABAC — decide from attributes

```bash
python3 abac.py
```
The two RBAC-impossible verdicts are *"alice edits an OUT-of-region device → DENY"* and *"alice edits in-region but OUTSIDE the window → DENY"*. In all three operator-write scenarios `alice`'s **role is identical**; the verdict flips on the **resource's region** and the **environment's change-window** — attributes RBAC never sees. One ABAC policy replaced three would-be roles.

### 3 · NACM — data ops

```bash
python3 nacm_eval.py alice create /devices/r1     # PERMIT — rule 'op-write-devices' (operator-rules)
python3 nacm_eval.py bob   update /devices/r1     # DENY   — no rule -> write-default=deny
python3 nacm_eval.py bob   read   /devices/r1     # PERMIT — no rule -> read-default=permit
```
`alice`'s write matches an explicit permit rule under `/devices`. `bob` has no write rule, so the write falls to **`write-default=deny`** and the read to **`read-default=permit`** — both decided by the **default**, not a rule.

### 4 · NACM — exec

```bash
python3 nacm_eval.py alice exec reboot     # PERMIT — rule 'op-exec-reboot'
python3 nacm_eval.py bob   exec reboot     # DENY   — no rule -> exec-default=deny
```
`exec` authorizes **invoking an RPC**, matched by **`rpc-name`**, not by a data path — a separate dimension from read/write. The operator has an explicit `exec` permit for `reboot`; the monitor has none, so `exec-default=deny` stops him.

### 5 · NACM — privilege escalation

```bash
python3 nacm_eval.py alice update /nacm     # DENY — rule 'deny-nacm' in rule-list 'protect-nacm'
```
`alice` *can* write `/devices`, but `protect-nacm` is ordered **before** `operator-rules` and denies **all** operations on `/nacm`. Because the engine is **first-match-wins**, the deny is reached before any operator permit — so she cannot edit the rules that limit her. Move `protect-nacm` after `operator-rules` (or delete it) and the escalation succeeds: ordering *is* the control.

### 6 · Audit the fail-open config

```bash
python3 nacm_eval.py bob   update /devices/r1 --ruleset nacm-weak.json   # PERMIT (!)
python3 nacm_eval.py alice update /nacm        --ruleset nacm-weak.json   # PERMIT (!)
```
Both succeed because of **one default** — `write-default: permit` (fail-open, so any unmatched write is allowed) — **and one missing rule-list** — there is no `protect-nacm`, so nothing guards `/nacm`. **One-line fix:** set `write-default` (and `exec-default`) to `deny` and restore the first-ordered `protect-nacm` deny rule on `/nacm`.

</details>

## Optional reading (later, not required)

- **RFC 8341** (NACM) — skim §3.4.4 (the access-decision algorithm) and the data model; it reads cleanly once you've run the engine.
- **NIST RBAC** model (INCITS 359) and **NIST SP 800-162** (ABAC) — the canonical definitions.
- **OWASP** — "Broken Access Control" (the #1 web risk) and the **IDOR** / authorization-testing guides — the same failure class, in web apps.

**Rules of engagement:** these are local policy files you own. Never edit a live NETCONF server's `/nacm` config, or test authorization against a device or system you don't own — a wrong NACM change can lock out an entire fleet.
