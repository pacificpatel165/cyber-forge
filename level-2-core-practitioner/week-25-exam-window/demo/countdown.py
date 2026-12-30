#!/usr/bin/env python3
"""Days to your exam and what to do in each stretch.  Usage: python3 countdown.py YYYY-MM-DD"""
import sys
from datetime import date, timedelta
if len(sys.argv) != 2:
    raise SystemExit(__doc__)
exam = date.fromisoformat(sys.argv[1])
left = (exam - date.today()).days
print(f"exam {exam}  |  {left} days left")
for back, what in [(28, "full mock, list weak objectives"), (14, "second mock, fix weak areas"), (7, "third mock under exam conditions"),
                   (2, "light review only, check ID and booking"), (1, "rest, sleep early")]:
    d = exam - timedelta(days=back)
    print(f"  {d}  ({back:>2} days before)  {what}{'   <- passed' if d < date.today() else ''}")
