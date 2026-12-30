# Visual lesson generator (Level 2, Week 13 onward)

One shared design for every week. `gen.py` is the page, `wNN.py` is one week's content.

```bash
python3 templates/visual-lesson/make.py
```

It rewrites `visual-lesson.html`, `03-questions.md`, `04-practice.md` and `06-commands.md` for the weeks listed in `make.py`.
Edit the content in `wNN.py`, not in those generated files.

Needs `tshark`, Python `scapy`, and the sample captures in each week's `demo/samples/` (stored in git from Week 13 on).
The `img/scene-*.gif` animations are recorded separately and are not rebuilt by this script.
Week 12 was built by hand and does not use this generator.

A spec may add an optional `play` block (reorder firewall rules, first match wins). Week 16 uses it.
Weeks 16 and 17 have command output pasted into `wNN.py` from a real run, because their commands need root and network namespaces.
