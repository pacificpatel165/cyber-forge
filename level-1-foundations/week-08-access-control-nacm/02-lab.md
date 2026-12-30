# Week 8 · Access control — RBAC, ABAC and NETCONF NACM — Lab

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> [!IMPORTANT]
> **Start clean, even if you jumped straight to this week.**
> **You need:** Docker. A fresh container is created below.
> From the repo folder, list leftovers from any week, then remove them:
> ```bash
> bash tools/lab-reset.sh          # lists only
> bash tools/lab-reset.sh --yes    # removes what was listed
> ```

> Everything runs in a throwaway Ubuntu container you own, against small **Python policy engines** you can read end-to-end — no network, no real devices. You'll build an **RBAC** check by hand, see **ABAC** express a rule RBAC can't, then spend most of the lab as the **NACM** engine (RFC 8341): evaluating real permit/deny decisions for an NMS device fleet, forging **privilege-escalation** attempts, and auditing a **fail-open** config.

![Where NACM sits — the server (PEP) asks the NACM engine (PDP) before any operation touches the datastore](img/nacm-architecture.svg)

---

## Contents

- [How to read this lab](#how-to-read-this-lab)
- [Set up the box](#set-up-the-box)
- [Part A — Basic (Tue): RBAC by hand (~15 min)](#part-a--basic-tue-rbac-by-hand-15-min)
- [Part B — Intermediate (Wed): ABAC — context RBAC can't express (~20 min)](#part-b--intermediate-wed-abac--context-rbac-cant-express-20-min)
- [Part C — Advanced (Thu): NACM — be the decision engine (~35 min)](#part-c--advanced-thu-nacm--be-the-decision-engine-35-min)
- [Part D — Detect & fix (Fri): audit a fail-open NACM config (~20 min)](#part-d--detect--fix-fri-audit-a-fail-open-nacm-config-20-min)
- [What "good" looks like this week](#what-good-looks-like-this-week)

---

## How to read this lab

Each command block is followed by a short **what it does / what you should see / why** note. Parts A–C build intuition from the simplest model (RBAC) to the real one (NACM); Part D is the audit. The policy engines are ~30–90 lines of readable Python — open them (`cat ~/demo/nacm_eval.py`) whenever a decision surprises you.

**Legal line:** everything here is a **local simulation** — you are evaluating policy files you own, on `127.0.0.1`, with no device touched. NACM decisions on a **real** NETCONF server change who can configure production routers; never edit a live `/nacm` config outside a lab you own.

---

## Set up the box

> **Fastest path** — from your WSL repo:
>
> ```bash
> cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-1-foundations/week-08-access-control-nacm
> bash start-lab.sh
> ```
>
> Then inside the container:

```bash
bash /lab/setup.sh                 # python3, jq, creates user 'alice'
cp -r /lab/demo ~/demo && cd ~/demo
jq . nacm-ruleset.json             # the NACM config you'll reason about in Part C
```

The `demo/` folder holds `rbac.py` (role check), `abac.py` (attribute policy), `nacm_eval.py` (the NACM engine), and two rulesets: `nacm-ruleset.json` (hardened) and `nacm-weak.json` (the fail-open config for Part D).

---

## Part A — Basic (Tue): RBAC by hand (~15 min)

**Model: RBAC.** Permissions attach to **roles**; users are granted **roles**; nobody holds a raw permission directly. `rbac.py` is that model in 30 lines.

### A1 · see the model — users, roles, effective permissions

```bash
python3 rbac.py
```

**What you should see:**

```
neha   roles=['admin']     perms=['device:read', 'device:write', 'nacm:write', 'user:manage']
alice  roles=['operator']  perms=['device:read', 'device:write']
bob    roles=['monitor']   perms=['device:read']
```

**Why:** each user's permissions are the **union** of their roles' permissions. `neha` is an `admin` (everything), `alice` an `operator` (device read+write), `bob` a `monitor` (read only). Nobody was handed a permission directly — they inherited it through a role. That indirection is the whole model.

### A2 · check a specific permission

```bash
python3 rbac.py alice device:write     # operator may write a device
python3 rbac.py bob   device:write     # monitor may not
python3 rbac.py alice nacm:write       # operator may NOT edit access control
```

**What you should see:**

```
ALLOW user=alice  needs device:write   (roles=['operator'])
DENY  user=bob    needs device:write   (roles=['monitor'])
DENY  user=alice  needs nacm:write     (roles=['operator'])
```

**Why it matters:** the third line is least privilege in action — `alice` can configure devices but **cannot** change the access-control rules, because `nacm:write` lives only in the `admin` role. **The weakness to feel:** this model can only decide from the *role*. The moment you need "operator may write **only in their region, only during a change window**," RBAC forces a new role per region × per shift — **role explosion**. That's Part B.

---

## Part B — Intermediate (Wed): ABAC — context RBAC can't express (~20 min)

**Model: ABAC.** A single **policy** decides from the **attributes** of the subject, resource, action, and environment — so context (region, time) enters the decision. `abac.py` encodes one contextual rule: *"an operator may write a device config, only in their own region, only during a change window."*

### B1 · run the policy across five scenarios

```bash
python3 abac.py
```

**What you should see:**

```
PERMIT alice edits an in-region device, in-window   (operator + same region + inside change window)
DENY   alice edits an OUT-of-region device          (region mismatch: subject=APAC resource=EMEA)
DENY   alice edits an in-region device, OUTSIDE the window (outside the approved change window)
DENY   bob (monitor) tries to write                 (only an operator may write a device config)
PERMIT bob (monitor) reads                          (read is allowed for any authenticated staff)
```

**Why this is the point:** lines 2 and 3 are decisions **RBAC simply cannot make** — `alice` has the exact same role in all three, yet the verdict flips on the **resource's region** and the **environment's change-window**. One policy expressed what would have been three extra roles in RBAC. Open it — `cat ~/demo/abac.py` — and notice the decision reads four inputs (`subject, resource, action, env`), not just a role. **The trade-off:** this expressiveness is why ABAC policies get hard to audit; most real systems are RBAC with a few such conditions attached — which is exactly NACM's shape.

---

## Part C — Advanced (Thu): NACM — be the decision engine (~35 min)

**This is the week.** `nacm_eval.py` implements the NACM decision (RFC 8341 §3.4.4): **recovery bypass → `enable-nacm` → rule-lists matched by group (first match wins) → per-operation default.** You'll feed it `<user> <operation> <target>` and read back the verdict *and the exact rule that decided it*.

First, read the ruleset you're enforcing:

```bash
jq '{defaults: {read: ."read-default", write: ."write-default", exec: ."exec-default"}, groups, rules: [.["rule-list"][].name]}' nacm-ruleset.json
```

**The shape:** `read-default=permit`, `write-default=deny`, `exec-default=deny` (**fail closed** on writes and RPCs); groups map users (`neha`→admin, `alice`→operator, `bob`→monitor, `carol`→auditor); and the ordered rule-lists are `protect-nacm`, `admin-rules`, `operator-rules`, `auditor-rules`.

### C1 · Request: operator writes a device config — expect PERMIT

```bash
python3 nacm_eval.py alice create /devices/r1/config
```

```
PERMIT user=alice  create /devices/r1/config     [groups=operator]  (rule 'op-write-devices' in rule-list 'operator-rules')
```

**Why:** `alice` is in `operator`. The engine walks her rule-lists in order — `protect-nacm` first (its `/nacm` deny rule doesn't match a `/devices` path), then `operator-rules`, where `op-write-devices` permits `create/update/delete` under `/devices`. First match wins → PERMIT.

### C2 · Request: the same write by a monitor, and a read — expect DENY then PERMIT

```bash
python3 nacm_eval.py bob update /devices/r1/config
python3 nacm_eval.py bob read   /devices/r1
```

```
DENY   user=bob    update /devices/r1/config     [groups=monitor]  (no matching rule -> write-default=deny)
PERMIT user=bob    read   /devices/r1            [groups=monitor]  (no matching rule -> read-default=permit)
```

**Why:** `bob` (monitor) has **no write rule**, so the write falls through to `write-default=deny` — **denied by default, not by an explicit rule**. His read falls through to `read-default=permit`. This is the whole safety of default-deny: you don't have to remember to deny monitors; you only ever *grant*.

### C3 · Request: invoking RPCs (`exec`) — operator yes, monitor no

```bash
python3 nacm_eval.py alice exec edit-config     # an operator's bread and butter
python3 nacm_eval.py alice exec reboot          # explicitly allowed too
python3 nacm_eval.py bob   exec reboot          # monitor cannot run RPCs
```

```
PERMIT user=alice  exec   edit-config            [groups=operator]  (rule 'op-exec-mgmt' in rule-list 'operator-rules')
PERMIT user=alice  exec   reboot                 [groups=operator]  (rule 'op-exec-reboot' in rule-list 'operator-rules')
DENY   user=bob    exec   reboot                 [groups=monitor]  (no matching rule -> exec-default=deny)
```

**Why:** `exec` authorizes **running an RPC** (a named action), matched by `rpc-name` — separate from data-node read/write. The operator has explicit `exec` permits for `edit-config` and `reboot`; the monitor has none, so `exec-default=deny` stops him. Least privilege: a monitor can look, never act.

### C4 · Forge-tests — privilege escalation, and why each fails

Now **you play the attacker** holding a valid-but-limited account. Read the comment before each — it says what you're trying to abuse.

```bash
# (a) PRIVILEGE ESCALATION: a valid operator tries to edit the ACCESS-CONTROL rules
#     themselves (/nacm) — if this worked, alice could grant herself admin.
python3 nacm_eval.py alice update /nacm

# (b) DEFAULT-DENY: a user in NO group tries to write.
python3 nacm_eval.py dave create /devices

# (c) THE BYPASS: the recovery session ignores NACM completely.
python3 nacm_eval.py root update /nacm --recovery
```

```
DENY   user=alice  update /nacm                  [groups=operator]  (rule 'deny-nacm' in rule-list 'protect-nacm')
DENY   user=dave   create /devices               [groups=(none)]  (no matching rule -> write-default=deny)
PERMIT user=root   update /nacm                  [recovery]  (recovery session -> NACM bypassed (RFC 8341 3.2.6))
```

> **What you should see — and exactly why:**
>
> - **(a)** `DENY … rule 'deny-nacm' in rule-list 'protect-nacm'`. `protect-nacm` is listed **before** `operator-rules` and denies **all** operations on `/nacm` for operators. So even though `alice` can write `/devices`, she is explicitly blocked from editing the rules that constrain her — **you protect the policy that protects everything.** Reorder or delete that rule-list and the escalation succeeds; this one rule is the difference.
> - **(b)** `DENY … write-default=deny`. `dave` belongs to no group, so **no rule-list applies to him at all** — the request falls straight through to the default, which is deny. An unknown identity gets nothing. That is fail-closed working.
> - **(c)** `PERMIT … recovery session -> NACM bypassed`. The recovery session is NACM's deliberate escape hatch so you can't permanently lock yourself out — and it is therefore the **most dangerous credential on the box**. In production it must be console-only, individually attributed, and audited. Leaving it enabled or shared hands out a silent master key.

---

## Part D — Detect & fix (Fri): audit a fail-open NACM config (~20 min)

`nacm-weak.json` is the same fleet with a misconfigured policy. Find what's wrong by **running the same requests against it** and watching denials turn into permits.

```bash
# what changed? (defaults + how many rule-lists)
jq '{read: ."read-default", write: ."write-default", exec: ."exec-default", rule_lists: [.["rule-list"][].name]}' nacm-weak.json

# the same three requests that were safe on the hardened config:
python3 nacm_eval.py bob    update /devices/r1/config --ruleset nacm-weak.json   # monitor writing!
python3 nacm_eval.py alice  update /nacm              --ruleset nacm-weak.json   # operator editing access control!
python3 nacm_eval.py dave   delete /devices/r1        --ruleset nacm-weak.json   # a nobody deleting!
```

```
PERMIT user=bob    update /devices/r1/config     [groups=monitor]  (no matching rule -> write-default=permit)
PERMIT user=alice  update /nacm                  [groups=operator]  (no matching rule -> write-default=permit)
PERMIT user=dave   delete /devices/r1            [groups=(none)]  (no matching rule -> write-default=permit)
```

**What the audit exposes:** two independent failures stack into a disaster — **`write-default: permit`** (fail-open: any gap grants a write) and **the missing `protect-nacm` rule-list** (nothing guards the access-control config). Together, a read-only monitor can reconfigure devices, a limited operator can rewrite the access rules to make themselves admin, and an unknown identity can delete config. Nothing errors — the wrong people just succeed.

**The fix:** flip `write-default` and `exec-default` to `deny`, and restore the `protect-nacm` deny rule on `/nacm`. Re-run the three requests against `nacm-ruleset.json` and confirm all three are now `DENY`.

**Model finding:**
> **Fail-open NACM with unprotected access-control subtree (Severity: Critical).** The NETCONF server's NACM config sets `write-default: permit` and `exec-default: permit` and defines **no deny rule** for the `/nacm` subtree (`jq` on the running config). **Impact:** any authenticated principal — including the read-only `monitor` group and identities in **no** group — can modify device configuration and invoke RPCs; worse, a non-admin can edit `/nacm` to grant themselves full control (privilege escalation). The management plane offers no least-privilege boundary. **Fix:** set `write-default` and `exec-default` to `deny` (fail closed); add a first-ordered `protect-nacm` rule-list denying all operations on `/nacm` to every non-admin group; grant each role only its required `exec`/data rules. **Verify:** `monitor` write → `access-denied`; non-admin `update /nacm` → `access-denied`; unknown principal → `access-denied` by default.

---

## What "good" looks like this week

- You can state the difference between **authentication** and **authorization** in one sentence, and say which Week 7 was.
- You built an **RBAC** check and felt **role explosion**, then saw **ABAC** decide from region + time.
- You drove the **NACM** engine through permit/deny for operator, monitor, admin and an unknown user, and can name the **first-match-wins** rule for each.
- You forced a **privilege-escalation** denial (`/nacm`), a **default-deny**, and the **recovery bypass**, and can explain each.
- You audited a **fail-open** config and wrote the finding: `write-default: permit` + unprotected `/nacm` = critical.
