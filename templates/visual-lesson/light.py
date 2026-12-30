"""Light visual page for the Level 1 weeks: one story, the week's diagrams, layers, quick patterns, words.
Usage (from the repo root): python3 templates/visual-lesson/light.py
"""
import glob, html, json, os, random, re
from gen import TPL
from light_data import WEEKS

CSS = re.search(r"<style>(.*?)</style>", TPL, re.S).group(1)
EXTRA = """
.gal{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin-top:20px}
.gal figure{margin:0;border:3px solid var(--line);border-radius:14px;overflow:hidden;background:#0d1117}
.gal img{display:block;width:100%;height:auto}.gal figcaption{background:var(--soft);padding:10px 14px;font-weight:600}
@media(max-width:860px){.gal{grid-template-columns:1fr}}
"""
NAV = [["stage", "Play", "#6a35c9"], ["diagrams", "Diagrams", "#1363d2"], ["layers", "Layers", "#0f7a45"], ["questions", "Patterns", "#b82424"], ["words", "Words", "#0b6f80"]]
E = lambda s: html.escape(str(s), quote=True)

JS = r"""
const G=JSON.parse(document.getElementById('D').textContent),$=i=>document.getElementById(i),E=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
let st=0;
function draw(){const s=G.scene,p=s.steps[st];
 $('aL').textContent=s.left;$('aR').textContent=s.right;
 $('aF').innerHTML=`<div class="ar ${p[1]}">${p[1]==='l'?'← ':''}${E(p[2])}${p[1]==='l'?'':' →'}</div>`;
 $('aT').innerHTML=s.steps.slice(0,st+1).map((x,i)=>`<div class="row ${i===st?x[5]:''}"><div class="k">${E(x[3])}</div><div class="v">${E(x[4])}</div></div>`).join('');
 $('aCap').innerHTML=`<b>Step ${st+1} of ${s.steps.length}.</b> ${E(p[0])}`;
 $('aDots').innerHTML=s.steps.map((_,i)=>`<i class="${i<=st?'on':''}"></i>`).join('');
 $('back').disabled=st===0;$('next').disabled=st===s.steps.length-1}
$('next').onclick=()=>{if(st<G.scene.steps.length-1){st++;draw()}};$('back').onclick=()=>{if(st>0){st--;draw()}};$('replay').onclick=()=>{st=0;draw()};draw();
const KC=['#c2571a','#0b6f80','#a3267a'];
$('quiz').innerHTML=G.Q.map((q,i)=>`<div class="qc" style="--c:#6a35c9"><h3>${E(q[0])}</h3><div class="o">${q[1].map((o,j)=>`<button data-q="${i}" data-o="${j}" style="--k:${KC[j]}"><i>${'ABC'[j]}</i><span>${E(o)}</span></button>`).join('')}</div><p id="a${i}" aria-live="polite">Pick one.</p></div>`).join('');
$('quiz').onclick=e=>{const b=e.target.closest('button');if(!b)return;const q=G.Q[+b.dataset.q],ok=+b.dataset.o===q[2];b.className=ok?'yes':'no';$('a'+b.dataset.q).innerHTML=ok?`<b>Right.</b> ${E(q[3])}`:'Not this one. Try again.'};
$('hidew').onclick=e=>{const h=$('fam').classList.toggle('hide');e.target.setAttribute('aria-pressed',h);e.target.textContent=h?'Show all meanings':'Hide meanings and test me';$('fam').querySelectorAll('.see').forEach(x=>x.classList.remove('see'))};
$('fam').onclick=e=>{const b=e.target.closest('button');if(b)b.classList.toggle('see')};
"""


def page(n, w, folder):
    R = random.Random(n)
    Q = []
    for q, right, w1, w2, why in w["q"]:
        o = [right, w1, w2]; R.shuffle(o); Q.append([q, o, o.index(right), why])
    figs = "".join(
        f'<figure><a href="img/{E(f)}"><img src="img/{E(f)}" alt="{E(cap)}" loading="lazy"></a><figcaption>{E(cap)}</figcaption></figure>'
        for f, cap in w["figs"])
    for f, _ in w["figs"]:
        assert os.path.exists(f"{folder}/img/{f}"), (n, f)
    cols = ["#6a35c9", "#b82424", "#1363d2", "#0f7a45", "#94552c"]
    layers = "".join(f'<div class="l" style="--c:{cols[i % 5]}"><b>{E(a)}</b><div class="d">{E(b)}</div></div>' for i, (a, b) in enumerate(w["layers"]))
    half = (len(w["words"]) + 1) // 2
    words = "".join(
        f'<div style="--c:{c}"><h3>{t}</h3>' + "".join(f"<button><b>{E(a)}</b><span>{E(b)}</span></button>" for a, b in part) + "</div>"
        for t, c, part in [("Know these", "#6a35c9", w["words"][:half]), ("And these", "#1363d2", w["words"][half:])])
    jump = "".join(f'<a href="#{i}" style="background:{c}">{t}</a>' for i, t, c in NAV)
    data = json.dumps(dict(scene=w["scene"], Q=Q), ensure_ascii=False).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Week {n} visual recap</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Lexend:wght@400;600;700&display=swap">
<style>{CSS}{EXTRA}</style></head><body>
<header class="band hero"><div class="in">
<div id="nojs"><b>This preview blocks scripts.</b><br>Use Live Preview in VS Code, or open the file in Chrome or Edge.</div><script>document.getElementById('nojs').remove()</script>
<div class="crumb"><span class="big">cyber-forge, Level 1, Week {n}</span><span>Visual recap, about 15 minutes</span></div>
<h1>{E(w["h1"])}</h1><p class="sub">{E(w["lead"])}</p>
<nav class="jump" aria-label="Sections">{jump}</nav>
<div class="stage" id="stage">
<div class="sc-top"><div class="actor" id="aL"></div><div class="flow" id="aF"></div><div class="actor" id="aR"></div></div>
<div class="tbl" id="aT"></div>
<div class="bar"><button id="back">Back</button><button id="next" style="background:#6a35c9;color:#fff;border-color:#6a35c9">Next step</button><button id="replay">Replay</button></div>
<div class="dots" id="aDots"></div></div>
<div class="cap" id="aCap" aria-live="polite"></div>
</div></header><main>
<section class="band" id="diagrams"><div class="in"><h2>The pictures</h2><p class="sub">Select one to open it full size.</p><div class="gal">{figs}</div></div></section>
<section class="band cmds" id="layers"><div class="in"><h2>{E(w["layh"])}</h2><div class="lay">{layers}</div></div></section>
<section class="band ques" id="questions"><div class="in"><h2>Quick patterns</h2><p class="sub">When you see this, think that. Longer questions are in <a href="03-questions.md">03-questions.md</a>.</p><div class="q" id="quiz"></div></div></section>
<section class="band" id="words"><div class="in"><h2>Words to know</h2><div class="lv"><button id="hidew" aria-pressed="false">Hide meanings and test me</button></div><div class="fam" id="fam" style="grid-template-columns:repeat(2,minmax(0,1fr))">{words}</div>
<p class="foot">Full lesson: <a href="01-theory.md">theory</a>, <a href="02-lab.md">lab</a>, <a href="04-practice.md">practice</a>.</p></div></section>
</main>
<script type="application/json" id="D">{data}</script>
<script>{JS}</script></body></html>
"""


def mark(path, pattern, line):
    s = open(path).read()
    if "visual-lesson.html" in s:
        return
    head, rest = s.split("\n", 1)
    open(path, "w").write(f"{head}\n\n{line}\n{rest}")


def colour_questions(path):
    s = open(path).read()
    for icon, names in [("🟩", "Basic"), ("🟦", "Mid|Intermediate"), ("🟪", "Advanced")]:
        s = re.sub(rf"^## (?=(?:{names}))", f"## {icon} ", s, flags=re.M)
        s = re.sub(rf"<summary>(?=Show (?:{names}))", f"<summary>{icon} ", s)
    open(path, "w").write(s)


if __name__ == "__main__":
    for n, w in WEEKS.items():
        folder = glob.glob(f"level-1-foundations/week-{n:02d}-*")[0]
        open(f"{folder}/visual-lesson.html", "w").write(page(n, w, folder))
        line = "👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview."
        for name in ("01-theory.md", "02-lab.md"):
            mark(f"{folder}/{name}", None, line)
        colour_questions(f"{folder}/03-questions.md")
        print(n, len(w["figs"]), "figures")
