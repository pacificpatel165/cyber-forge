#!/usr/bin/env python3
"""
rbac.py — Role-Based Access Control in ~30 lines.

The RBAC idea: permissions are attached to ROLES, and users are granted ROLES.
Nobody gets a permission directly — they get it *through* a role. That one layer
of indirection is the whole model (and its whole limitation: see abac.py).

Usage:
  python3 rbac.py                 # show every user's roles and effective permissions
  python3 rbac.py <user> <perm>   # check one permission, e.g.  python3 rbac.py alice device:write
"""
import sys

# role -> the permissions that role grants
ROLE_PERMS = {
    "admin":    {"device:read", "device:write", "nacm:write", "user:manage"},
    "operator": {"device:read", "device:write"},
    "monitor":  {"device:read"},
}

# user -> the roles that user holds
USER_ROLES = {
    "neha":  {"admin"},
    "alice": {"operator"},
    "bob":   {"monitor"},
}


def perms(user):
    out = set()
    for role in USER_ROLES.get(user, set()):
        out |= ROLE_PERMS.get(role, set())
    return out


def can(user, perm):
    return perm in perms(user)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        u, p = sys.argv[1], sys.argv[2]
        verdict = "ALLOW" if can(u, p) else "DENY "
        print("%s user=%-6s needs %-14s (roles=%s)" % (verdict, u, p, sorted(USER_ROLES.get(u, []))))
    else:
        for u in USER_ROLES:
            print("%-6s roles=%-13s perms=%s" % (u, sorted(USER_ROLES[u]), sorted(perms(u))))
