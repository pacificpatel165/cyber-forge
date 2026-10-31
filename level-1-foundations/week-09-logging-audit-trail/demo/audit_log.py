#!/usr/bin/env python3
"""
audit_log.py — what a GOOD audit event looks like, and a scenario to analyse.

A useful audit record answers the five W's for every security-relevant action:
  WHO   (actor)        WHAT  (action + target)
  WHEN  (timestamp)    WHERE (source_ip / host)      + the OUTCOME (success/deny)
...plus a correlation id so related events can be stitched together.

This writes a realistic day of events to audit.jsonl (one JSON object per line —
"JSONL", the format SIEMs ingest), including a brute-force burst and an off-hours
change, so log_analyze.py has something to find.

Run:  python3 audit_log.py          # writes ~/audit.jsonl
"""
import json, os, datetime

OUT = os.path.expanduser("~/audit.jsonl")
_SEQ = 0


def audit(actor, action, target, outcome, source_ip, when, **extra):
    """Emit one structured audit event (the 5 W's + outcome + correlation id)."""
    global _SEQ
    _SEQ += 1
    event = {
        "ts": when,                      # WHEN  (ISO 8601, with timezone in real life)
        "actor": actor,                  # WHO
        "action": action,                # WHAT (verb)
        "target": target,                # WHAT (object)
        "outcome": outcome,              # success | failure | deny
        "source_ip": source_ip,          # WHERE
        "corr_id": "evt-%04d" % _SEQ,    # stitch related events together
    }
    event.update(extra)
    with open(OUT, "a") as f:
        f.write(json.dumps(event) + "\n")
    return event


def t(h, m):
    return "2026-11-02T%02d:%02d:00" % (h, m)


SCENARIO = [
    # normal working-hours activity
    ("alice", "login",      "console",            "success", "10.0.0.5",  t(9, 2)),
    ("alice", "edit-config","/devices/r1",        "success", "10.0.0.5",  t(9, 15)),
    ("bob",   "login",      "console",            "success", "10.0.0.6",  t(9, 30)),
    ("bob",   "read-config","/devices/r1",        "success", "10.0.0.6",  t(9, 31)),
    # a brute-force burst: many failed logins from one IP in minutes
    ("admin", "login",      "console",            "failure", "203.0.113.9", t(11, 1)),
    ("admin", "login",      "console",            "failure", "203.0.113.9", t(11, 1)),
    ("admin", "login",      "console",            "failure", "203.0.113.9", t(11, 2)),
    ("admin", "login",      "console",            "failure", "203.0.113.9", t(11, 2)),
    ("admin", "login",      "console",            "failure", "203.0.113.9", t(11, 3)),
    ("admin", "login",      "console",            "success", "203.0.113.9", t(11, 4)),
    # a privilege change (always worth flagging)
    ("admin", "grant-role", "bob -> admin",       "success", "203.0.113.9", t(11, 6)),
    # an off-hours edit to the access-control config (ties to Week 8)
    ("bob",   "edit-config","/nacm",              "success", "10.0.0.6",  t(23, 47)),
]

if __name__ == "__main__":
    open(OUT, "w").close()   # start fresh
    for actor, action, target, outcome, ip, when in SCENARIO:
        audit(actor, action, target, outcome, ip, when)
    print("wrote %d audit events to %s" % (len(SCENARIO), OUT))
    print("peek:  head -3 ~/audit.jsonl   |   analyse:  python3 log_analyze.py")
