# Week 8 · Access control — RBAC, ABAC and NETCONF NACM — Deep dive

> One sitting, ~40 min. The mechanism under the lab — how NACM *actually* matches a rule, why ordering and defaults are the whole game — then where access control is going (ReBAC), the authz bug class you'll attack later (IDOR), and the AI/ML detection angle. Links are **optional**.

## How a NACM rule actually matches

The lab's engine is faithful to RFC 8341, and the matching has three independent dimensions that **all** must hold for a rule to fire:

- **module-name** — which YANG module the target belongs to (`*` = any). In practice most rules use `*` or name one module (e.g. `ietf-interfaces`).
- **access-operations** — a subset of `{create, read, update, delete, exec}` (or `*`). The requested operation must be in the set.
- **the target** — and this is the subtle part: a rule is **either** a *data-node rule* (it has a **`path`**) **or** an *RPC rule* (it has an **`rpc-name`**), never both. A data-node rule governs `read`/`create`/`update`/`delete` on that path and its descendants; an RPC rule governs `exec` of that RPC. A path rule **never** authorizes an RPC, and vice-versa — which is exactly the bug you'd hit if you treated `edit-config` (an RPC) as if a `/devices` path rule covered it. (That was a real bug while building this lab's engine.)

Path matching is **subtree**: a rule on `/devices` covers `/devices/r1/config`. That's why one `/nacm` deny rule protects the entire access-control subtree, and why a single `/` permit is "allow everything." The decision is **first-match-wins across ordered rule-lists then ordered rules**, so *position* is a security property: the `protect-nacm` deny only works because it's ordered before the operator's permits.

## Why defaults and policy-protection are the real controls

Two settings decide whether a NACM config is safe, and neither is a rule:

- **The three defaults.** `read-default`/`write-default`/`exec-default` are the verdict when **nothing matches** — the catch-all. Setting the write/exec defaults to **deny** means you only ever author *permit* rules, and every gap is closed automatically (**fail closed**). Flip them to `permit` and every gap is an open door you have to remember to shut (**fail open**) — the single most common NACM misconfiguration.
- **Protecting the policy.** The access-control config is itself data in the datastore (`/nacm`). If a role can write it, that role can grant itself anything — so the config must contain an explicit, early-ordered **deny on `/nacm`** for every non-admin. Access control that doesn't protect *itself* is a lock whose key is left in the door.

These two are why the Part D "fail-open" config is *critical* rather than merely sloppy: permissive defaults **plus** an unprotected `/nacm` means privilege escalation is one `edit-config` away.

## Beyond RBAC and ABAC — where this is going (ReBAC)

RBAC answers "what **role** are you?"; ABAC answers "what are the **attributes**?"; the newer model, **ReBAC (Relationship-Based Access Control)**, answers "what is your **relationship** to this object?" — *you may edit this document because you are its owner's teammate on the project it belongs to.* Google's **Zanzibar** (the engine behind Drive/YouTube permissions) popularised it, and open implementations (OpenFGA, SpiceDB, Ory Keto) are now common for application authorization. It's effectively ABAC specialised to **graph relationships**, and it scales the "resource ownership" check that plain RBAC can't express. For device management, NACM's path-scoping is still the standard, but ReBAC is worth knowing as the direction app-layer authz has taken.

## The bug class you'll attack later — IDOR / broken access control

"Broken Access Control" is OWASP's **#1** web risk, and its most common shape is **IDOR (Insecure Direct Object Reference)**: the app checks that you're *authenticated* and have the right *role*, but never checks that the specific **object** you asked for is **yours**. `GET /api/invoice/1004` returns someone else's invoice because the handler trusted the role and ignored ownership. It's **horizontal** escalation (same privilege level, wrong tenant) and it's the exact gap ABAC/ReBAC close — the decision must include a *resource* attribute (owner, tenant, region), not just the subject's role. In Level 2 you'll hunt these; the mental model is this week's: *authentication is not authorization, and role is not ownership.*

## The AI/ML angle — detecting authorization abuse

Access control decisions are a dense, high-signal event stream — your Elastic/telemetry background again, and authz abuse is often **quiet** (nothing errors; the wrong principal simply succeeds), so detection matters as much as prevention:

- **Privilege probing** — a burst of `access-denied` responses from one principal is someone mapping what they *can't* do before finding what they can. A rising deny-rate per account is a cheap, strong feature.
- **Out-of-role actions** — a **write or exec from a `monitor` or service group**, or any principal acting outside its historical operation set. This is the "role suddenly does something new" signal, and it catches both compromise and misconfiguration.
- **Edits to the policy itself** — **any** `create/update/delete` on the `/nacm` subtree is rare and high-stakes; alert on all of it. An attacker's first move after landing a privileged-ish account is often to widen their own access.
- **Context anomalies** — config changes **outside approved change windows**, from a new source ASN, or at odd hours; the same account acting from two places at once (Week 7's reuse signal, applied to the management plane).
- **Permission drift** — accounts accumulating group memberships over time without removals; a model that scores "privilege creep" against job function flags accounts to review.

**Honest caveat:** triage signals, not verdicts — a legitimate emergency change happens off-hours, and a new operator's first writes look anomalous. The model ranks; a human (or your Level-3 pipeline) decides. Same discipline as every week.

## Your NETCONF / NMS tie-in

This is the control that most directly protects your fleet. Operators authenticate via OIDC SSO (Week 7); **NACM** then decides what each may do on each device. The design that holds: RBAC groups with **least privilege**, **deny-by-default** writes and RPCs, an **explicit `/nacm` deny** for non-admins, **per-RPC** exec rules (operators get `edit-config`/`reboot`, not `delete-config`), region-scoped data rules where the platform supports it, narrow **service-account** groups, and a **console-only, audited recovery session**. Pair that config with the detection features above as Level-3 NMS monitoring rules on your existing NETCONF audit stream, and a compromised operator account bends the fleet a little instead of breaking it.

## Optional links (follow on a revisit)
- **RFC 8341** — NACM; read §3.4.4 (the access-decision algorithm) with the lab engine open beside it.
- **RFC 6241** (NETCONF) and **RFC 8040** (RESTCONF) — what NACM guards.
- **NIST INCITS 359** (RBAC) and **NIST SP 800-162** (ABAC) — the canonical model definitions.
- **OWASP Top 10 — A01 Broken Access Control**, and the **Authorization Testing** / **IDOR** cheat sheets.
- **Google Zanzibar** paper and **OpenFGA** / **SpiceDB** — relationship-based authorization for app layers.
