# Week 8 · Access control — RBAC, ABAC and NETCONF NACM — my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### Authentication vs authorization, in one line each


### RBAC vs ABAC, in one line each
- RBAC —
- ABAC —


### The NACM decision order (from memory, 4 steps)
1.
2.
3.
4.


### The `/nacm` deny rule — what it stops and why ordering matters


### What broke / gotchas (mine)


### Follow-ups / questions for next week (logging & the audit trail)


---

# Glossary — abbreviations & keywords

Quick lookup for every term this week throws at you.

| Term | Meaning |
|---|---|
| **AuthN** (Authentication) | proving **who** you are (Week 7) |
| **AuthZ** (Authorization) | deciding **what** you may do (this week) |
| **Access control** | the machinery that enforces authorization |
| **DAC** (Discretionary Access Control) | the resource **owner** grants access (Linux file perms, ACLs) |
| **MAC** (Mandatory Access Control) | central **labels/clearances** users can't override (SELinux, AppArmor) |
| **RBAC** (Role-Based Access Control) | permissions attach to **roles**; users are granted roles |
| **ABAC** (Attribute-Based Access Control) | a **policy** decides from attributes of subject/resource/action/environment |
| **ReBAC** (Relationship-Based Access Control) | decide from your **relationship** to the object (Google Zanzibar, OpenFGA) |
| **Role** | a named bundle of permissions (a NACM **group** is a role) |
| **Permission** | the right to perform an operation on a resource |
| **ACL** (Access Control List) | a per-object "who may do what" list |
| **PoLP** (Principle of Least Privilege) | grant the **minimum** access needed, nothing more |
| **SoD** (Separation of Duties) | split a sensitive task so no single person can complete it |
| **Default-deny / fail-closed** | refuse anything not explicitly permitted (safe) |
| **Fail-open** | permit anything not explicitly denied (dangerous) |
| **Privilege escalation** | gaining more access than granted — **vertical** (higher role) or **horizontal** (another tenant) |
| **IDOR** (Insecure Direct Object Reference) | accessing another user's object because only the role, not **ownership**, was checked |
| **NACM** (NETCONF Access Control Model, RFC 8341) | RBAC-style authorization for NETCONF/RESTCONF |
| **NETCONF** (RFC 6241) | config protocol over structured RPCs |
| **RESTCONF** (RFC 8040) | HTTP/JSON front end to the same datastore |
| **YANG** | the data-modelling language for config & state |
| **RPC** (Remote Procedure Call) | a named operation, e.g. `edit-config`, `reboot` |
| **PEP** (Policy Enforcement Point) | intercepts the request and enforces the decision (the NETCONF server) |
| **PDP** (Policy Decision Point) | decides permit/deny from the policy (the NACM engine) |
| **group** (NACM) | maps users -> a role; rule-lists apply to groups |
| **rule-list** (NACM) | an ordered set of rules that applies to named groups |
| **rule** (NACM) | module-name + access-operations + a target (**path** for data, **rpc-name** for exec) + action |
| **access-operations** | `create` / `read` / `update` / `delete` / `exec` (or `*`) |
| **read/write/exec-default** | the verdict when no rule matches (set each `permit` or `deny`) |
| **enable-nacm** | master switch; `false` turns NACM off (everyone full access) |
| **recovery session** | a session that **bypasses** NACM so you can't lock yourself out |
| **first-match-wins** | the first matching rule (across ordered rule-lists) decides — order is a control |

# Reference

## 1. Setup

```bash
bash start-lab.sh
bash /lab/setup.sh                 # python3, jq, user 'alice'
cp -r /lab/demo ~/demo && cd ~/demo
jq . nacm-ruleset.json             # the hardened NACM config
```

## 2. RBAC + ABAC

```bash
python3 rbac.py                    # users -> roles -> effective permissions
python3 rbac.py alice device:write # ALLOW   (operator role carries it)
python3 rbac.py alice nacm:write   # DENY    (only the admin role has it)
python3 abac.py                    # one policy decides from region + change-window (context RBAC can't)
```

## 3. NACM — evaluate decisions (hardened ruleset)

```bash
python3 nacm_eval.py alice create /devices/r1/config   # PERMIT (op-write-devices)
python3 nacm_eval.py bob   update /devices/r1/config   # DENY   (write-default=deny)
python3 nacm_eval.py bob   read   /devices/r1          # PERMIT (read-default=permit)
python3 nacm_eval.py alice exec   reboot               # PERMIT (op-exec-reboot)
python3 nacm_eval.py bob   exec   reboot               # DENY   (exec-default=deny)
python3 nacm_eval.py alice update /nacm                # DENY   (deny-nacm in protect-nacm) <- escalation blocked
python3 nacm_eval.py dave  create /devices             # DENY   (no group -> write-default)
python3 nacm_eval.py root  update /nacm --recovery     # PERMIT (recovery bypass)
```

## 4. The ruleset shape (ietf-netconf-acm, simplified)

```
enable-nacm: true
read-default: permit   write-default: deny   exec-default: deny     <- fail CLOSED
groups:   admin=[neha]  operator=[alice]  monitor=[bob]  auditor=[carol]
rule-list (ordered, first match wins):
  protect-nacm   -> deny ALL on /nacm for operator/monitor/auditor   <- protect the policy
  admin-rules    -> permit * (catch-all, no path/rpc)
  operator-rules -> exec edit-config & reboot; write /devices
  auditor-rules  -> exec get-config
```
A rule is **either** a data rule (`path`, governs read/create/update/delete) **or** an RPC rule (`rpc-name`, governs `exec`) — never both. Paths match the **subtree** (`/devices` covers `/devices/r1/config`).

## 5. Audit a fail-open config (Part D)

```bash
jq '{write: ."write-default", exec: ."exec-default", rule_lists:[.["rule-list"][].name]}' nacm-weak.json
python3 nacm_eval.py bob   update /devices/r1 --ruleset nacm-weak.json   # PERMIT (!) monitor writing
python3 nacm_eval.py alice update /nacm        --ruleset nacm-weak.json   # PERMIT (!) operator edits access control
```
Two flaws stack: **`write-default: permit`** (fail-open) **+ no `protect-nacm`** (unprotected `/nacm`). Fix: set write/exec defaults to `deny` and restore the first-ordered `/nacm` deny rule.

## 6. Gotchas

| Symptom | Cause | Fix |
|---|---|---|
| a `/devices` path rule seems to allow `reboot` | treating an RPC as a data op | `exec` matches **rpc-name**, not path — add an explicit `exec` rule |
| operator can edit `/nacm` | no `protect-nacm`, or it's ordered **after** the permit | put a `/nacm` deny rule-list **first** (first-match-wins) |
| everyone has full access | `enable-nacm: false`, or permit defaults | enable NACM; set write/exec defaults to `deny` |
| a `monitor` can write | `write-default: permit` | set `write-default: deny` (fail closed) |
| `nacm_eval.py` prints usage | missing one of `<user> <op> <target>`, or `--ruleset` value swallowed | pass exactly three positionals; `--ruleset FILE` after them |

## 7. Tie-in + where this goes

- **NETCONF/NMS:** operators SSO via OIDC (Week 7), then **NACM** bounds them — RBAC groups, deny-by-default writes/RPCs, explicit `/nacm` deny, per-RPC exec rules, console-only audited recovery, narrow service-account groups.
- **Next week (logging & the audit trail):** auditd/journald, log forwarding, and what a good audit log must capture — including the access-control events (denies, `/nacm` edits, out-of-role actions) this week says to watch.
- **Detection (Level 3):** privilege probing (deny bursts), out-of-role writes/exec, any edit to `/nacm`, off-window config changes — Elastic rules on the NETCONF audit stream.
- **Attack (Level 2):** broken access control / **IDOR** — the same "role is not ownership" gap, in web/APIs.
