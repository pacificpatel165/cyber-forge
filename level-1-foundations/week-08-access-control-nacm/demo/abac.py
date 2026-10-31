#!/usr/bin/env python3
"""
abac.py — Attribute-Based Access Control in ~40 lines.

Where RBAC decides from a user's ROLE alone, ABAC decides from ATTRIBUTES of four
things at once: the SUBJECT (who), the RESOURCE (what), the ACTION (how), and the
ENVIRONMENT (when/where). That lets one policy express a contextual rule RBAC
can't easily:

  "An operator may WRITE a device config, but ONLY for devices in their own region,
   and ONLY during an approved change window."

In pure RBAC you'd need a separate role per region x per time window (role
explosion). In ABAC it's a single policy over attributes.

Run it:  python3 abac.py
"""


def decide(subject, resource, action, env):
    # default deny — say yes only when a clause explicitly allows it
    if action == "read":
        return "PERMIT", "read is allowed for any authenticated staff"

    if action == "write":
        if subject["role"] != "operator":
            return "DENY", "only an operator may write a device config"
        if subject["region"] != resource["region"]:
            return "DENY", "region mismatch: subject=%s resource=%s" % (subject["region"], resource["region"])
        if not env["in_change_window"]:
            return "DENY", "outside the approved change window"
        return "PERMIT", "operator + same region + inside change window"

    return "DENY", "no policy clause matched this action"


SCENARIOS = [
    # (label, subject, resource, action, env)
    ("alice edits an in-region device, in-window",
     {"user": "alice", "role": "operator", "region": "APAC"},
     {"id": "r1", "region": "APAC"}, "write", {"in_change_window": True}),
    ("alice edits an OUT-of-region device",
     {"user": "alice", "role": "operator", "region": "APAC"},
     {"id": "r9", "region": "EMEA"}, "write", {"in_change_window": True}),
    ("alice edits an in-region device, OUTSIDE the window",
     {"user": "alice", "role": "operator", "region": "APAC"},
     {"id": "r1", "region": "APAC"}, "write", {"in_change_window": False}),
    ("bob (monitor) tries to write",
     {"user": "bob", "role": "monitor", "region": "APAC"},
     {"id": "r1", "region": "APAC"}, "write", {"in_change_window": True}),
    ("bob (monitor) reads",
     {"user": "bob", "role": "monitor", "region": "APAC"},
     {"id": "r1", "region": "APAC"}, "read", {"in_change_window": False}),
]

if __name__ == "__main__":
    for label, s, r, a, e in SCENARIOS:
        verdict, why = decide(s, r, a, e)
        print("%-6s %-44s (%s)" % (verdict, label, why))
