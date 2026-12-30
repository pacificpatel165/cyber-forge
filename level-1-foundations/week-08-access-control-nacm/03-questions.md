# Week 8 · Access control — RBAC, ABAC and NETCONF NACM — Questions

> Answer without looking first, then expand **Show … answers** under each level to check.

## 🟩 Basic (recall + understanding)

1. Define **authentication** and **authorization** in one line each. Which one was Week 7?
2. In **RBAC**, how does a user end up with a permission — directly, or through something else?
3. What does **default-deny** (fail-closed) mean, and which NACM settings control it?
4. What is **NACM**, and which protocols does it guard?
5. Name the operation categories a NACM request can be, and which act on **data** vs invoke an **RPC**.

<details><summary>🟩 Show Basic answers</summary>

1. **Authentication (AuthN)** = proving *who* you are (a login/token/cert). **Authorization (AuthZ)** = deciding *what* that identity may do. Week 7 was authentication; Week 8 is authorization.
2. **Through a role.** Permissions attach to roles; users are granted roles and inherit the roles' permissions. Nobody holds a raw permission directly — that one layer of indirection *is* RBAC.
3. **Default-deny** means an operation succeeds only if a rule *explicitly* permits it; anything not allowed is refused. In NACM it's set by **`write-default`** and **`exec-default`** = `deny` (and `read-default`, usually `permit`). The opposite, `permit` defaults, is **fail-open**.
4. **NACM (NETCONF Access Control Model, RFC 8341)** is the standard authorization layer a server applies to every operation. It guards **NETCONF** (RFC 6241) and **RESTCONF** (RFC 8040) — the same datastore reached two ways.
5. **`read`** and the write family **`create` / `update` / `delete`** act on a **data node** (matched by a `path`); **`exec`** authorizes invoking an **RPC** (matched by an `rpc-name`, e.g. `edit-config`, `reboot`).

</details>

## 🟦 Mid (apply + analyse)

1. Give a rule **RBAC can't easily express** but **ABAC can**, and say why.
2. Why does almost every NACM config include an **explicit deny on `/nacm`**? What attack does it stop?
3. Walk the **NACM decision order** — the four steps from request to verdict.
4. A monitor's write is denied even though there is **no deny rule** matching it. Explain exactly how.

<details><summary>🟦 Show Mid answers</summary>

1. *"An operator may write a device config **only in their own region** and **only during a change window**."* RBAC decides from the **role alone**, so it would need a separate role per region × per shift (role explosion). ABAC decides from **attributes** — subject.region vs resource.region, and environment.change_window — in a single policy, so the same role yields different verdicts depending on context.
2. Because a principal who can **edit the access-control rules** can grant themselves anything — the ultimate privilege escalation. The explicit `deny` on `/nacm`, placed in a rule-list ordered **before** the role's own permit rules, stops non-admins from modifying the policy that constrains them. You protect the policy that protects everything.
3. (i) **Recovery session?** → permit (bypass). (ii) **`enable-nacm` = false?** → permit (NACM off). (iii) **Walk the rule-lists** whose groups include the user's groups, in order; within each, rules in order — the **first matching rule's action wins** (matched on operation + path/rpc-name). (iv) **No match** → the per-operation **default** (`read`/`write`/`exec`-default).
4. The monitor group has **no rule that permits a write**, and none that denies it either — so the request **matches nothing** and falls through to **`write-default`**, which is `deny`. It's denied *by the default*, not by a rule. That's the safety of fail-closed: you only ever write *grant* rules; denials happen automatically.

</details>

## 🟪 Advanced (design + evaluate — architect level)

1. Design the **NACM strategy** for the NetMind NMS fleet: groups, defaults, protecting `/nacm`, per-RPC exec rules, the recovery session, and service accounts.
2. The **recovery session** bypasses NACM entirely. Why does it exist, and how do you stop it from being a backdoor?
3. An **operator account is compromised**. With a sound NACM config, what can and can't the attacker do — and what should **detection** flag?
4. For a **multi-region fleet with change windows**, is RBAC or ABAC the right call — and how might you combine them?

<details><summary>🟪 Show Advanced answers</summary>

1. **Groups (roles):** `admin` (full), `operator` (device writes + a whitelist of RPCs), `monitor` (read-only), `auditor` (read + specific get RPCs), plus a narrow `svc-*` group per service account. **Defaults:** `read-default: permit`, `write-default: deny`, `exec-default: deny` — fail closed. **Protect the policy:** a first-ordered `protect-nacm` rule-list denying **all** operations on `/nacm` to every non-admin group. **Exec rules:** grant operators only the RPCs they need (`edit-config`, `reboot`), **not** `delete-config` or `copy-config` to arbitrary targets — per-`rpc-name` permits, not a blanket exec allow. **Data rules:** operators write under `/devices` only. **Recovery:** console-only, individually attributed, logged. **Service accounts:** their own group with the minimum data/RPC scope, never reused across services. Net: least privilege per role, deny-by-default, policy self-protected.
2. It exists so an administrator **cannot permanently lock themselves out** — a mis-written rule that denied everyone, with no bypass, would brick the management plane. You keep it from being a backdoor by: binding it to **local console / out-of-band only** (never a network session), making it an **individually named** account (no shared "root"), **alerting** on every recovery login, time-boxing its use, and reviewing it in every access audit. It's a fire axe behind glass, not a daily door.
3. **Can't:** touch `/nacm` (explicit deny), run RPCs outside the operator whitelist, write outside `/devices`, or read/write another region's data **if** you've added ABAC-style resource-scoping. **Can:** do anything a legitimate operator can — reconfigure in-scope devices, run `edit-config`/`reboot`. So NACM **bounds the blast radius** but doesn't make a stolen operator account harmless. **Detection should flag:** any write/exec from a `monitor` or service group, **any** edit to the `/nacm` subtree, a sudden spike in `access-denied` responses (privilege probing), config changes **outside change windows**, and the same account acting from two sources at once (Week 7's token/session reuse signal).
4. **Both.** Use **RBAC** as the backbone — stable roles (`operator`, `monitor`) everyone understands and audits. Layer **ABAC-style conditions** for the contextual parts RBAC can't hold: region-scoping (subject.region must equal resource.region) and change-window gating (environment). This "RBAC + attributes" hybrid is what NACM itself is (groups + path/operation conditions) and what most mature systems converge on — roles for coarse structure, attributes for the fine, contextual edges. Pure ABAC everywhere becomes unauditable; pure RBAC explodes.

</details>
