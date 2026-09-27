# How to use this repo

## The weekly rhythm (~6 hrs)
| Day | File | ~Time |
| --- | --- | --- |
| Mon | 01-theory.md | 45 min |
| Tue | 02-lab.md (basic) | 45 min |
| Wed | 02-lab.md (intermediate part) | 60 min |
| Thu | 02-lab.md (advanced) + 04-practice.md | 60–75 min |
| Fri | detect & fix (in lab.md) | 45 min |
| Sat | 03-questions.md + notes.md write-up | 60 min |
| Sun | rest / catch-up | — |

## The 5-part structure (every topic)
1. **01-theory.md** — only the theory you need, with a networking analogy.
2. **02-lab.md** — see it happen, then do it, then chain it.
3. **03-questions.md** — basic / mid / advanced, with an answer key.
4. **04-practice.md** — a guided room or a from-memory drill.
5. **05-deep-dive.md** — the layer underneath + the AI/ML angle.
Plus **notes.md** — your own capture (this is the part that makes it stick).

## Workflow
1. New week arrives (from the daily task or generated on request).
2. Files land in `level-N-*/week-NN-*/`.
3. You review, do the labs, fill `notes.md` in your own words.
4. `git add . && git commit -m "week NN: <topic>"` and push to your private `cyber-forge`.
5. Update `PROGRESS.md`.

## Confluence mirror
The markdown here is the source of truth. Once the Atlassian connector is set up, each week's files can be published as Confluence pages. Keep editing markdown; treat Confluence as read-only.

## Rules of engagement
Attack only what you own or platforms that grant permission (TryHackMe, HTB, deliberately vulnerable apps). Never scan or attack your employer's network, your ISP, or any public IP.
