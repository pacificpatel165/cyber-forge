#!/usr/bin/env python3
"""
log_analyze.py — turn an audit log into findings (detection, the Level-3 preview).

Reads the JSONL audit log that audit_log.py produced and runs three simple,
high-signal detections over it:
  1. brute force      — many failed logins from one source_ip in a short window
  2. privilege change — any grant-role / admin / nacm edit (rare, high-stakes)
  3. off-hours change  — a config change outside working hours (09:00-18:00)

These are triage SIGNALS, not verdicts (a late change may be a real emergency) —
exactly the discipline you'll formalise as detection-as-code in Level 3.

Run:  python3 log_analyze.py            # reads ~/audit.jsonl
      python3 log_analyze.py FILE       # or a file you name
"""
import json, os, sys
from collections import defaultdict

PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/audit.jsonl")
FAIL_THRESHOLD = 5                         # failed logins from one IP that trips the alarm
WORK_START, WORK_END = 9, 18               # 09:00-18:00 local = "in hours"


def load(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def hour(ev):
    return int(ev["ts"][11:13])


def main():
    events = load(PATH)
    findings = []

    # 1. brute force: count failed logins per source_ip
    fails = defaultdict(list)
    for e in events:
        if e["action"] == "login" and e["outcome"] == "failure":
            fails[e["source_ip"]].append(e)
    for ip, evs in fails.items():
        if len(evs) >= FAIL_THRESHOLD:
            followed = any(
                e["action"] == "login" and e["outcome"] == "success" and e["source_ip"] == ip
                for e in events
            )
            tail = " then a SUCCESS (likely compromise)" if followed else ""
            findings.append("BRUTE-FORCE   %d failed logins from %s%s" % (len(evs), ip, tail))

    # 2. privilege change
    for e in events:
        if e["action"] == "grant-role" or e["target"] == "/nacm":
            findings.append("PRIV-CHANGE   %s %s %s  (%s, %s)" %
                            (e["actor"], e["action"], e["target"], e["outcome"], e["ts"]))

    # 3. off-hours config change
    for e in events:
        if e["action"] in ("edit-config", "grant-role") and not (WORK_START <= hour(e) < WORK_END):
            findings.append("OFF-HOURS     %s %s %s at %s (outside %02d:00-%02d:00)" %
                            (e["actor"], e["action"], e["target"], e["ts"][11:16], WORK_START, WORK_END))

    print("analysed %d events from %s\n" % (len(events), PATH))
    if not findings:
        print("no findings.")
    else:
        # de-dup while keeping order (an off-hours /nacm edit hits two rules)
        seen = set()
        for f in findings:
            if f not in seen:
                print("  " + f)
                seen.add(f)


if __name__ == "__main__":
    main()
