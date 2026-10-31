#!/usr/bin/env python3
"""
nacm_eval.py — a faithful, readable NACM evaluator (NETCONF Access Control Model, RFC 8341).

NACM answers ONE question: given an *already-authenticated* user, is this
operation on this target ALLOWED? It is authorization, not authentication.

The decision follows RFC 8341 section 3.4.4:
  1. recovery session        -> PERMIT (bypasses NACM entirely)
  2. enable-nacm = false      -> PERMIT (NACM turned off)
  3. walk the rule-lists that apply to the user's GROUPS, in order;
     the FIRST matching rule's action (permit/deny) wins.
  4. no rule matched          -> the default for that operation:
     read-default / write-default / exec-default.

Operations (NACM): read | create | update | delete | exec
  - read/create/update/delete act on a DATA NODE (a path like /devices/r1).
  - exec authorizes invoking an RPC (an action like edit-config or reboot).

Usage:
  python3 nacm_eval.py <user> <operation> <target> [--recovery] [--ruleset FILE]
Examples:
  python3 nacm_eval.py alice create /devices/r1/config
  python3 nacm_eval.py bob   update /devices/r1/config
  python3 nacm_eval.py alice update /nacm
  python3 nacm_eval.py alice exec   reboot
  python3 nacm_eval.py root  update /nacm --recovery
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_OPS = {"create", "update", "delete"}          # the "write" family
ALL_OPS  = {"read", "create", "update", "delete", "exec"}


def load_ruleset(path):
    with open(path) as f:
        return json.load(f)


def user_groups(cfg, user):
    return {g for g, members in cfg.get("groups", {}).items() if user in members}


def op_in(rule, op):
    ops = rule.get("access-operations", "*")
    return ops == "*" or op in ops.split()


def path_matches(rule_path, target):
    """A data-node rule path matches the target if it is the target or a parent of it."""
    if rule_path in ("*", "/"):
        return True
    rp = rule_path.rstrip("/").split("/")
    tp = target.rstrip("/").split("/")
    return tp[: len(rp)] == rp                      # segment-aware prefix match


def rule_matches(rule, op, target):
    if not op_in(rule, op):
        return False
    has_rpc = "rpc-name" in rule
    has_path = "path" in rule
    if op == "exec":
        # an RPC rule (or a catch-all with neither path nor rpc) can authorize exec;
        # a pure data-node rule (has a path, no rpc-name) never authorizes an RPC.
        if has_path and not has_rpc:
            return False
        return rule.get("rpc-name", "*") in ("*", target)
    # a data operation: a path rule (or a catch-all) applies;
    # a pure RPC rule (has rpc-name, no path) never authorizes a data-node op.
    if has_rpc and not has_path:
        return False
    return path_matches(rule.get("path", "/"), target)


def decide(cfg, user, op, target, recovery=False):
    if recovery:
        return "PERMIT", "recovery session -> NACM bypassed (RFC 8341 3.2.6)"
    if not cfg.get("enable-nacm", True):
        return "PERMIT", "NACM disabled (enable-nacm=false) -> everyone gets full access"

    groups = user_groups(cfg, user)
    for rl in cfg.get("rule-list", []):
        rl_groups = set(rl.get("groups", []))
        if "*" not in rl_groups and rl_groups.isdisjoint(groups):
            continue                                # this rule-list doesn't apply to the user
        for rule in rl.get("rules", []):
            if rule_matches(rule, op, target):
                action = rule.get("action", "deny").upper()
                return action, "rule '%s' in rule-list '%s'" % (rule.get("name"), rl.get("name"))

    # no rule matched -> fall back to the per-operation default
    if op == "read":
        d = cfg.get("read-default", "permit")
        kind = "read-default"
    elif op == "exec":
        d = cfg.get("exec-default", "permit")
        kind = "exec-default"
    else:
        d = cfg.get("write-default", "deny")
        kind = "write-default"
    return d.upper(), "no matching rule -> %s=%s" % (kind, d)


def main():
    argv = list(sys.argv[1:])
    recovery = "--recovery" in argv
    ruleset = HERE + "/nacm-ruleset.json"
    if "--ruleset" in argv:
        i = argv.index("--ruleset")
        ruleset = argv[i + 1]
        del argv[i:i + 2]                           # drop both the flag and its value
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 3:
        print(__doc__)
        sys.exit(1)
    user, op, target = args
    if op not in ALL_OPS:
        print("operation must be one of:", " ".join(sorted(ALL_OPS)))
        sys.exit(1)

    cfg = load_ruleset(ruleset)
    verdict, why = decide(cfg, user, op, target, recovery)
    groups = ",".join(sorted(user_groups(cfg, user))) or "(none)"
    tag = "recovery" if recovery else "groups=" + groups
    print("%-6s user=%-6s %-6s %-22s [%s]  (%s)" % (verdict, user, op, target, tag, why))


if __name__ == "__main__":
    main()
