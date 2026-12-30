# Week 8 · Access control — RBAC, ABAC and NETCONF NACM — Theory

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> 45 minutes, Monday. Week 7 answered **"who are you?"** (authentication). Week 8 answers the very next question: **"what are you allowed to do?"** — **authorization**. You'll meet the four classic access-control models, drill **RBAC vs ABAC**, and then spend most of the week on **NACM**, the authorization engine that guards every NETCONF/RESTCONF operation on a managed device — your NMS world, exactly.

---

## Contents

- [Abbreviations (quick reference)](#abbreviations-quick-reference)
- [Authentication vs authorization](#authentication-vs-authorization)
- [The four access-control models](#the-four-access-control-models)
- [RBAC — roles carry the permissions](#rbac--roles-carry-the-permissions)
- [ABAC — a policy over attributes](#abac--a-policy-over-attributes)
- [NACM — access control for NETCONF/RESTCONF](#nacm--access-control-for-netconfrestconf)
- [How NACM decides (RFC 8341)](#how-nacm-decides-rfc-8341)
- [Default-deny and least privilege](#default-deny-and-least-privilege)
- [Where access control fails](#where-access-control-fails)
- [Your NETCONF / NMS tie-in](#your-netconf--nms-tie-in)
- [What's current vs broken (2026)](#whats-current-vs-broken-2026)
- [The through-line](#the-through-line)

---

## Abbreviations (quick reference)

Skim once, then refer back as the terms appear below.

| Term | Expands to | In one line |
|---|---|---|
| **AuthN** | Authentication | proving **who** you are (Week 7) |
| **AuthZ** | Authorization | deciding **what** you may do (this week) |
| **DAC** | Discretionary Access Control | the resource **owner** grants access (e.g. file permissions) |
| **MAC** | Mandatory Access Control | a central **label/clearance** policy users can't override (e.g. SELinux) |
| **RBAC** | Role-Based Access Control | permissions attach to **roles**; users are granted roles |
| **ABAC** | Attribute-Based Access Control | a **policy** decides from attributes of subject/resource/action/environment |
| **ACL** | Access Control List | a per-object list of "who may do what" |
| **PoLP** | Principle of Least Privilege | grant the **minimum** access needed, nothing more |
| **SoD** | Separation of Duties | split a sensitive task so no one person can do it all |
| **NACM** | NETCONF Access Control Model | RFC 8341 — RBAC-style authorization for NETCONF/RESTCONF |
| **PEP** | Policy Enforcement Point | the component that **intercepts** a request and enforces the decision |
| **PDP** | Policy Decision Point | the component that **decides** permit/deny from the policy |
| **NETCONF** | Network Configuration Protocol | RFC 6241 — configure devices over a structured RPC protocol |
| **RESTCONF** | REST Configuration protocol | RFC 8040 — an HTTP/JSON front end to the same data |
| **YANG** | Yet Another Next Generation | the data-modelling language for NETCONF/RESTCONF config & state |
| **RPC** | Remote Procedure Call | a request to run an operation (e.g. `edit-config`, `reboot`) |
| **RFC** | Request For Comments | an IETF standards document (NACM is RFC 8341) |
| **NMS** | Network Management System | your domain — the platform that manages network devices |

---

## Authentication vs authorization

These two words get blurred, but they are different steps and they fail differently:

- **Authentication (AuthN)** — *who are you?* A login, a token, a certificate. That was Week 7.
- **Authorization (AuthZ)** — *what may you do?* Given a proven identity, can it read this, write that, run this command? That's this week.

A system can authenticate you perfectly and still be wildly insecure if it then lets **any** authenticated user do **anything**. Most "privilege escalation" findings live here, in the gap between a valid login and a least-privilege decision. Access control is the machinery that closes that gap.

## The four access-control models

Before the specifics, the map. There are four classic models, and they differ in **what the decision is based on**:

![Four access-control models — DAC, MAC, RBAC, ABAC — and what each decides from](img/access-control-models.svg)

- **DAC (Discretionary Access Control)** — the **owner** of a resource decides who gets in, at their discretion. Linux file permissions (`chmod`), POSIX ACLs, and "share this doc" buttons are DAC. Flexible, but access sprawls because every owner decides independently.
- **MAC (Mandatory Access Control)** — a **central policy** assigns labels/clearances that users **cannot** override. SELinux and AppArmor enforce MAC on Linux; military classification ("Secret", "Top Secret") is the classic example. Rigid, but very strong.
- **RBAC (Role-Based Access Control)** — permissions bundle into **roles**; users are granted roles. This is what most enterprises and **NACM** use.
- **ABAC (Attribute-Based Access Control)** — a **policy** weighs **attributes** of the subject, resource, action, and environment at request time. The most expressive, and the most complex.

The rest of the week lives in RBAC and ABAC, then NACM (which is RBAC).

## RBAC — roles carry the permissions

The RBAC idea is one layer of indirection: **nobody gets a permission directly — they get a role, and the role carries the permissions.**

![RBAC as a user to role to permission chain, vs ABAC as a policy over attributes](img/rbac-vs-abac.svg)

So `alice` is granted the `operator` role, and `operator` carries `{device:read, device:write}`. To answer "can alice write?" you look up her roles and union their permissions. The strength is that it's **simple and auditable** — "who is an admin?" is one query, and granting a new hire access is "give them the operator role," not wiring up dozens of individual permissions.

The weakness is **role explosion**. The moment requirements get contextual — "operators may write, but only to devices in their own region, and only during a change window" — pure RBAC forces you to invent a role per region × per shift × per condition. The role list balloons, and the model stops being auditable. That's the itch ABAC scratches.

## ABAC — a policy over attributes

ABAC decides from **attributes of four things at once**: the **subject** (role, region, clearance), the **resource** (owner, sensitivity, region), the **action** (read/write/delete), and the **environment** (time of day, source IP, change-window status). A single policy can then say:

> *"An operator may **write** a device config, but only for devices in **their own region**, and only **during an approved change window**."*

In RBAC that's a combinatorial pile of roles; in ABAC it's one policy evaluated per request. The cost is complexity: policies grow intricate and are harder to audit at a glance than a flat list of roles. Most real systems are **RBAC with a few attribute-based conditions bolted on** — which is exactly the shape NACM takes (groups + rules, with path and operation conditions).

## NACM — access control for NETCONF/RESTCONF

Now the main event, and it's pure NMS. **NACM (NETCONF Access Control Model, RFC 8341)** is the standard authorization layer a NETCONF/RESTCONF server applies to **every** operation a client attempts. It is **RBAC**: users belong to **groups** (the roles), and **rule-lists** grant those groups permission to run RPCs or touch data nodes.

![Where NACM sits: client, server (PEP), NACM engine (PDP), datastore](img/nacm-architecture.svg)

The architecture is the classic **PEP/PDP** split:

- the **NETCONF server** is the **PEP (Policy Enforcement Point)** — it intercepts every `edit-config`, every RPC, every data read, *before* it touches the datastore;
- the **NACM engine** is the **PDP (Policy Decision Point)** — it consults the `ietf-netconf-acm` config (groups, rule-lists, defaults) and returns **permit** or **deny**;
- only on **permit** does the operation reach the **datastore** (the YANG config/state). On **deny**, the server returns `access-denied` and nothing changes.

This is the authorization layer that decides whether an authenticated operator can actually reconfigure a router — the single most security-relevant control on the management plane.

## How NACM decides (RFC 8341)

The decision is a fixed sequence (RFC 8341 §3.4.4). Learn this flow and you can predict any NACM outcome:

![The NACM decision flow — recovery, enable-nacm, rule-lists by group, then per-operation default](img/nacm-decision-flow.svg)

1. **Recovery session?** A special "recovery" session (think console root) **bypasses NACM entirely** → permit. It exists so you can't lock yourself out — and it's exactly why that session must be tightly controlled.
2. **`enable-nacm` = false?** If NACM is turned off, every request is permitted. (A dangerous switch — see failures below.)
3. **Walk the rule-lists** whose `group` set includes one of the user's groups, **in order**; within each, walk its **rules** in order. The **first matching rule wins** — its `action` (permit/deny) is the answer. A rule matches on the **operation** (`read`/`create`/`update`/`delete`/`exec`) and a **target**: a data-node **path** (for data ops) or an **rpc-name** (for `exec`).
4. **No rule matched?** Fall back to the per-operation **default**: `read-default`, `write-default`, or `exec-default` — each independently `permit` or `deny`.

The five NACM operations map onto what a client does: `read` (get/get-config), `create`/`update`/`delete` (the "write" family, via edit-config), and `exec` (invoking an RPC such as `reboot`).

## Default-deny and least privilege

Two principles decide whether all of the above is safe:

- **Principle of Least Privilege (PoLP)** — grant the **minimum** each role needs. A `monitor` gets read; an `operator` gets device writes but **not** the right to edit the access-control rules themselves; only `admin` gets everything.
- **Default-deny (fail closed)** — set `write-default` and `exec-default` to **deny**, so an operation succeeds **only** if a rule *explicitly* permits it. The opposite, `permit` defaults, is **fail-open**: forget a rule and you've silently granted access. Good access control is deny-by-default with narrow, explicit allows.

A classic least-privilege rule, present in almost every real NACM config: an **explicit deny** on the `/nacm` subtree for everyone except admins — because a user who can edit the access-control rules can grant themselves anything. Protect the policy that protects everything.

## Where access control fails

Authorization bugs are where real breaches often land, because they're quiet — nothing errors, the wrong person just succeeds:

- **Fail-open defaults** — `write-default: permit`, so any gap grants access.
- **NACM disabled** — `enable-nacm: false` turns the whole model off; every authenticated user gets root-equivalent control.
- **Unprotected `/nacm`** — no deny rule on the access-control config, so a non-admin can rewrite the rules in their own favour (privilege escalation).
- **Over-broad groups** — putting everyone in one group with a permissive rule; or a wildcard `*` group with `permit`.
- **Abused recovery session** — the NACM bypass left enabled or shared.
- **Horizontal escalation (IDOR-style)** — a valid user accesses *another* tenant's/region's data because the policy checks the role but not the *resource's* owner (exactly the gap ABAC closes).

You'll expose the first three live in the lab's audit, Part D.

## Your NETCONF / NMS tie-in

This is the most directly applicable week yet. On your platforms: operators authenticate via OIDC SSO (Week 7), and then **NACM** decides what each can do on each device. The right design is RBAC groups (`admin` / `operator` / `monitor` / `auditor`) with **default-deny writes**, an **explicit deny on `/nacm`**, per-RPC `exec` rules (an operator may run `edit-config` and `reboot` but not `delete-config`), and a locked-down recovery session. Service accounts get their own narrow group. Get NACM right and a compromised or careless operator account can't take down the fleet; get it wrong (fail-open, NACM off) and authentication was theatre.

## What's current vs broken (2026)

- **Model:** RBAC with least-privilege groups ✔ · one giant "admin" group everyone's in ✘.
- **Defaults:** `write-default`/`exec-default` = **deny** (fail closed) ✔ · permit defaults (fail open) ✘.
- **Policy protection:** explicit **deny on `/nacm`** for non-admins ✔ · anyone can edit the rules ✘.
- **Recovery:** recovery session tightly controlled + audited ✔ · left enabled/shared ✘.
- **Review:** periodic access review + SoD on sensitive ops ✔ · permissions only ever added, never pruned ✘.

## The through-line

Week 7 proved identity; Week 8 **bounds** it. The whole craft is: pick a model (RBAC for most, ABAC where context matters), grant **least privilege**, **deny by default**, and **protect the policy itself**. NACM is that craft standardised for NETCONF/RESTCONF — groups, ordered rules, per-operation defaults, a guarded recovery path. In Level 2 you'll *attack* weak authorization (privilege escalation, IDOR, fail-open configs); in Level 3 you'll *detect* it (a monitor account suddenly issuing writes, edits to the `/nacm` subtree). Learn RBAC vs ABAC and the NACM decision flow here, and you can design a management plane where an authenticated identity still can't do more than its job.
