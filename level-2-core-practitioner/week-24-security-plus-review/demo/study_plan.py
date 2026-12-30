#!/usr/bin/env python3
"""Share your study hours by exam weight AND weakness.
Usage: python3 study_plan.py HOURS s1 s2 s3 s4 s5     (s = your practice score % per domain)
"""
import sys
D = [("1 General Security Concepts", 16), ("2 Threats, Vulnerabilities, Attacks", 24),
     ("3 Security Architecture", 19), ("4 Security Operations", 27), ("5 Program Management", 14)]
if len(sys.argv) != 7:
    raise SystemExit(__doc__)
hours, scores = float(sys.argv[1]), [float(x) for x in sys.argv[2:]]
need = [w * max(100 - s, 5) for (_, w), s in zip(D, scores)]
print(f"{'domain':<38}{'weight':>7}{'score':>7}{'hours':>7}")
for (name, w), s, n in zip(D, scores, need):
    print(f"{name:<38}{w:>6}%{s:>6.0f}%{hours * n / sum(need):>7.1f}")
print(f"weighted score now: {sum(w * s for (_, w), s in zip(D, scores)) / 100:.0f}%")
