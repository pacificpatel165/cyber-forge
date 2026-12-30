#!/usr/bin/env python3
"""Checks the whole repo: shell syntax, Python syntax, relative links, private keys.  Changes nothing.
Usage (from anywhere): python3 tools/check_repo.py
"""
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
SKIP = {".git", "Claude outputs", ".venv", "node_modules", "__pycache__"}


def files(*suffixes):
    for p in sorted(ROOT.rglob("*")):
        if p.is_file() and p.suffix in suffixes and not SKIP & set(p.relative_to(ROOT).parts):
            yield p


def links(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix == ".md":
        text = re.sub(r"(?ms)^\s*(```|~~~).*?^\s*\1", "", text)   # code blocks are examples, not links
        text = re.sub(r"`[^`\n]*`", "", text)
        return re.findall(r"\]\(([^)\s]+)\)", text)
    text = re.sub(r"(?s)<script.*?</script>", "", text)
    return re.findall(r'(?:href|src)="([^"]+)"', text)


problems = []
for p in files(".sh"):
    r = subprocess.run(["bash", "-n", str(p)], capture_output=True, text=True)
    if r.returncode:
        problems.append(f"shell syntax: {p.relative_to(ROOT)}: {r.stderr.strip()}")
for p in files(".py"):
    try:
        compile(p.read_text(encoding="utf-8"), str(p), "exec")
    except SyntaxError as e:
        problems.append(f"python syntax: {p.relative_to(ROOT)}:{e.lineno}: {e.msg}")
for p in files(".md", ".html"):
    if "templates" in p.relative_to(ROOT).parts:
        continue
    for link in links(p):
        target = unquote(link.split("#")[0])
        if target and not re.match(r"[a-z][a-z0-9+.-]*:", target) and not (p.parent / target).exists():
            problems.append(f"broken link: {p.relative_to(ROOT)} -> {link}")
key = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----\s*\n[A-Za-z0-9+/]{40}")
for p in files(".md", ".txt", ".py", ".sh", ".html", ".json", ".yml", ".pem", ".key", ""):
    if key.search(p.read_text(encoding="utf-8", errors="ignore")):
        problems.append(f"private key: {p.relative_to(ROOT)}")

print("\n".join(problems) or "repo checks passed")
sys.exit(1 if problems else 0)
