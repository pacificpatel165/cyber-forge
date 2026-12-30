# Shared generator for Level-2 visual lessons (Week 12 look, data-driven scene engine)
import json,html
def E(s): return html.escape(str(s),quote=True)

TPL=r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<meta name="claude:search" content="__SEARCH__">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Lexend:wght@400;600;700&display=swap">
<style>
:root{color-scheme:light dark;--sun:light-dark(#fff3c9,#2a2513);--bg:light-dark(#fff,#17150f);--ink:light-dark(#1b1a17,#f6f1e3);--soft:light-dark(#f4efe1,#26231a);--line:light-dark(#d9d1bc,#454030);--mut:light-dark(#5c574a,#bdb59f);
--a1:#6a35c9;--a2:#1363d2;--good:#0f8a4d;--bad:#cf2f2f;--warn:#94552c}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}html{scroll-padding-top:16px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Lexend,system-ui,sans-serif;overflow-x:clip}
.band{padding:clamp(32px,5vw,64px) max(5vw,16px)}.in{max-width:min(1500px,100%);margin:auto}
h1,h2,h3,p{margin:0}h1{font-size:clamp(30px,5vw,50px);line-height:1.05;letter-spacing:-.02em}h2{font-size:clamp(24px,3.4vw,36px);line-height:1.1}h3{font-size:19px;line-height:1.25}
.sub{margin-top:10px;max-width:68ch;color:var(--mut)}
code,pre,.m{font-family:"JetBrains Mono",ui-monospace,Consolas,monospace}
button{font:inherit;color:inherit;cursor:pointer;min-height:44px;border-radius:10px;border:2px solid currentColor;background:none;padding:8px 14px}
button:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid #1363d2;outline-offset:3px}
a{color:inherit}
.hero{background:var(--sun);color:var(--ink);padding-top:clamp(24px,3vw,40px)}
#nojs{background:#b82424;color:#fff;border-radius:12px;padding:16px 18px;margin:0 0 18px}#nojs b{font-size:17px}
.crumb{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:14px;margin-bottom:14px}.crumb .big{font-weight:700}.crumb button{margin-left:auto;background:#1b1a17;color:#fff;border-color:#1b1a17}
.rule{display:inline-block;margin-top:14px;background:#b82424;color:#fff;border-radius:8px;padding:8px 14px;font-size:15px}
.jump{display:flex;gap:8px;overflow-x:auto;margin-top:18px;padding-bottom:4px}.jump a{flex:none;text-decoration:none;color:#fff;border-radius:9px;padding:11px 14px;font-size:15px}
.pick{display:flex;flex-wrap:wrap;gap:8px;margin-top:22px}
.pick button{background:var(--bg)}.pick button[aria-pressed=true]{background:#1b1a17;color:#fff;border-color:#1b1a17}
/* scene */
.stage{background:#1363d2;border-radius:18px;padding:clamp(14px,2vw,26px);margin-top:18px;color:#fff}
.sc-top{display:grid;grid-template-columns:1fr minmax(180px,1.1fr) 1fr;gap:10px;align-items:stretch}
.actor{background:rgba(255,255,255,.14);border:2px solid rgba(255,255,255,.5);border-radius:12px;padding:12px;text-align:center;font-weight:600}
.actor.mid{background:#6a35c9;border-color:#fff}.actor .r{display:block;font-size:13px;font-weight:400;opacity:.9;margin-top:4px}
.flow{display:flex;flex-direction:column;justify-content:center;gap:8px;min-width:120px}
.ar{position:relative;font-size:13px;text-align:center;padding:6px 4px;border-radius:7px;font-weight:600}
.ar.r{background:#0f8a4d}.ar.l{background:#1363d2;border:1px solid #fff}.ar.bad{background:#cf2f2f}.ar.warn{background:#94552c}.ar .s{display:block;font-weight:400;opacity:.92;font-size:12px}
.tbl{margin-top:14px;background:#fff;color:#1b1a17;border-radius:12px;overflow:hidden}
.tbl .row{display:grid;grid-template-columns:minmax(120px,1fr) 2fr;border-top:1px solid var(--line);font-size:14px}
.tbl .row:first-child{border-top:0}.tbl .k{color:var(--ink);padding:9px 14px;font-weight:600;background:var(--soft)}.tbl .v{padding:9px 14px;font-family:"JetBrains Mono",monospace;overflow-wrap:anywhere}
.tbl .row.hot .v{background:#ffe0e0;color:#b82424;font-weight:700}.tbl .row.ok .v{background:#dff3e6;color:#0a7340;font-weight:700}
.bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:14px}
.bar code{background:#14131a;color:#f6f1e3;border-radius:8px;padding:9px 13px;font-size:14px;flex:1;min-width:200px;overflow-wrap:anywhere}
.cap{margin-top:14px;background:var(--bg);color:var(--ink);border-radius:12px;padding:14px 16px;min-height:60px}
.verd{margin-top:12px;border-radius:12px;padding:14px 18px;font-weight:600;color:#fff}.verd.good{background:#0f8a4d}.verd.bad{background:#cf2f2f}.verd.warn{background:#94552c}
.dots{display:flex;gap:6px;margin-top:12px}.dots i{height:9px;flex:1;border-radius:5px;background:rgba(255,255,255,.3)}.dots i.on{background:#fff}
/* rule order play */
.rr{display:grid;grid-template-columns:30px 1fr 46px 46px;gap:8px;align-items:center;background:var(--soft);border:3px solid var(--line);border-radius:12px;padding:8px 10px;margin-top:8px}
.rr code{font-size:13px;overflow-wrap:anywhere}.rr.won.a{border-color:var(--good);background:color-mix(in srgb,var(--good) 18%,var(--bg))}.rr.won.d{border-color:var(--bad);background:color-mix(in srgb,var(--bad) 18%,var(--bg))}.rr.skip{opacity:.5}
.rr button:disabled{opacity:.3}
/* layer map */
.lay{display:flex;flex-direction:column;gap:10px;margin-top:20px}
.lay .l{display:grid;grid-template-columns:140px 1fr;gap:14px;align-items:center;border-left:8px solid var(--c);background:var(--soft);border-radius:0 12px 12px 0;padding:12px 16px}
.lay .l b{font-size:17px}.lay .l .d{font-size:14px;color:var(--mut)}
/* commands */
.cmds{background:var(--soft)}
.lv{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}.lv button[aria-pressed=true]{background:#1b1a17;color:#fff;border-color:#1b1a17}
.two{display:grid;grid-template-columns:260px 1fr;gap:16px;margin-top:16px}
.list{display:flex;flex-direction:column;gap:6px}.list button{text-align:left;border-color:var(--line)}.list button[aria-pressed=true]{border-color:var(--a1);background:color-mix(in srgb,var(--a1) 12%,var(--bg))}
.card{background:var(--bg);border:2px solid var(--line);border-radius:14px;padding:16px 18px}
.card pre{background:#14131a;color:#f6f1e3;border-radius:10px;padding:12px 14px;overflow-x:auto;font-size:13px;margin:10px 0}.card pre mark{background:#473; color:#ffd866;padding:0 2px;border-radius:3px}
.dec{display:grid;gap:6px;margin-top:8px}.dec div{display:grid;grid-template-columns:150px 1fr;gap:10px;font-size:14px}.dec code{color:var(--a1);font-weight:700}
.outp{background:#0c1016;color:#cfe3ff;border-radius:10px;padding:12px 14px;overflow-x:auto;font-size:13px;white-space:pre-wrap;margin-top:8px}
.notes{margin-top:10px;font-size:14px;color:var(--mut)}
/* defend */
.def{background:light-dark(#e9f6ee,#10231a)}
.d2{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:18px}
.sw{display:flex;flex-direction:column;gap:12px}.sw button{text-align:left;border-color:var(--good);padding:12px 16px}.sw button[aria-pressed=true]{background:var(--good);color:#fff}
.res{background:var(--bg);border:2px solid var(--good);border-radius:14px;padding:16px}
/* practice */
.prac{background:light-dark(#efe9fb,#1c1629)}
.mis{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin-top:22px}
.mi{background:var(--bg);border:3px solid var(--c);border-radius:16px;overflow:hidden;display:flex;flex-direction:column}
.mi header{background:var(--c);color:#fff;padding:14px 18px;display:grid;grid-template-columns:44px 1fr auto;gap:12px;align-items:center}
.mi header i{font:700 22px/44px Lexend,sans-serif;width:44px;height:44px;border-radius:50%;background:#fff;color:var(--c);text-align:center}.mi header span{font-size:14px}
.mi .b{padding:16px 18px 18px;display:grid;gap:12px;align-content:start;flex:1}
details summary{cursor:pointer;font-weight:600;min-height:44px;padding:9px 14px;border-radius:10px;border:2px solid var(--c)}details[open] summary{background:var(--c);color:#fff}details p{padding:10px 4px 0}
.do{background:#1b1a17;color:#f6f1e3;border-radius:9px;padding:9px 12px;margin-top:8px;font-size:13px;overflow-wrap:anywhere;display:block}.do em{font:600 12px Lexend,sans-serif;display:block;color:#c3a4ff}
.fin{border-top:2px dashed var(--c);padding-top:12px;margin-top:auto;display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;align-items:center}.fin span{flex:1 1 200px;font-size:14px}
.fin button[aria-pressed=true]{background:#0f8a4d;color:#fff;border-color:#0f8a4d}
.boss{margin-top:20px;background:#1b1a17;color:#fff;border-radius:16px;padding:22px}.boss h3{color:#ffcb2e;margin-bottom:6px}
/* questions */
.ques{background:light-dark(#f1ebfd,#1e1730)}
.score{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:22px}
.score button{background:var(--bg);border:3px solid var(--c);text-align:left;padding:12px 16px}.score button[aria-pressed=true]{background:var(--c);color:#fff}.score b{display:block;font-size:19px}
.pips{display:flex;gap:5px;margin-top:8px}.pips i{height:10px;flex:1;border-radius:5px;background:var(--line)}.pips .y{background:#2fc47a}.pips .n{background:#ff8a7a}
.q{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin-top:20px}
.qc{background:var(--bg);border:3px solid var(--c);border-radius:16px;overflow:hidden}
.qc h3{background:var(--c);color:#fff;padding:14px 18px;font-size:17px}
.qc .o{display:grid;gap:9px;padding:16px 18px 6px}
.qc .o button{display:grid;grid-template-columns:34px 1fr;gap:12px;align-items:center;text-align:left;font-size:15px;border:2px solid var(--k);padding:7px 12px 7px 8px;background:color-mix(in srgb,var(--k) 9%,var(--bg))}
.qc .o i{font:700 16px/34px Lexend,sans-serif;width:34px;height:34px;border-radius:8px;background:var(--k);color:#fff;text-align:center}
.qc .o .yes{background:#0f8a4d;border-color:#0f8a4d;color:#fff}.qc .o .yes i{background:#fff;color:#0f8a4d}.qc .o .no{opacity:.6;text-decoration:line-through}
.qc p{padding:4px 18px 16px;font-size:15px}.qc small{font-size:13px;color:var(--mut);display:block;margin-top:4px}
.say{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:16px}.say summary{height:100%;background:var(--bg)}.say p{font-size:15px}
.cert{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}.cert span{border:2px solid #1363d2;border-radius:8px;padding:5px 11px;font-size:14px}
/* words */
.fam{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px;margin-top:20px}
.fam h3{color:#fff;background:var(--c);border-radius:12px 12px 0 0;padding:12px 16px;font-size:16px}
.fam button{display:block;width:100%;text-align:left;border:2px solid var(--c);border-top:0;border-radius:0;padding:12px 16px;background:color-mix(in srgb,var(--c) 10%,var(--bg));min-height:110px}.fam button:last-child{border-radius:0 0 12px 12px}
.fam b{font:700 17px "JetBrains Mono",monospace;display:block}.fam small{font-size:13px;display:block;color:var(--mut)}.fam span{font-size:15px;display:block;margin-top:3px}
.hide button:not(.see) small,.hide button:not(.see) span{visibility:hidden}
.foot{font-size:14px;color:var(--mut);margin-top:30px;max-width:85ch}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
@media(max-width:860px){.two{grid-template-columns:1fr}.d2,.mis,.q,.say{grid-template-columns:1fr}.fam{grid-template-columns:1fr 1fr}.list{flex-direction:row;overflow-x:auto}.list button{flex:0 0 200px}}
@media(max-width:560px){.flow{min-width:0}.fam{grid-template-columns:1fr}.fam button{min-height:0}.sc-top{grid-template-columns:1fr}.score b{font-size:16px}}
</style></head><body>
<header class="band hero"><div class="in">
<div id="nojs"><b>This preview blocks scripts, so the simulator is blank.</b><br>In VS Code, install <b>Live Preview</b> (by Microsoft), then right-click the file and choose Show Preview. Or open the file in Chrome or Edge.</div><script>document.getElementById('nojs').remove()</script>
<div class="crumb"><span class="big">__CRUMB__</span><span>Before: __PREV__</span><span>Next: __NEXT__</span><span>About 60 minutes</span><button id="full" hidden>Full screen</button></div>
<h1>__H1__</h1>
<p class="sub">__LEAD__</p>
<nav class="jump" id="jump" aria-label="Sections"></nav>
<p class="rule">__RULE__</p>
<div class="pick" id="scen" role="group" aria-label="Scenario"></div>
<div class="stage" id="stage">
<div class="sc-top"><div class="actor" id="aL"></div><div class="flow" id="aF"></div><div class="actor" id="aR"></div></div>
<div class="tbl" id="aT"></div>
<div class="bar"><code id="aCmd"></code><button id="back">Back</button><button id="next" style="background:#6a35c9;color:#fff;border-color:#6a35c9">Next step</button><button id="replay">Replay</button></div>
<div class="dots" id="aDots"></div>
</div>
<div class="cap" id="aCap"></div>
<div class="verd" id="aVerd" hidden></div>
</div></header>
<main>
__PLAY__
<section class="band" id="layers"><div class="in"><h2>__LAYH__</h2><p class="sub">__LAYSUB__</p><div class="lay" id="lay"></div></div></section>
<section class="band cmds" id="commands"><div class="in"><h2>Commands, every part explained</h2><p class="sub">Each part of the command is explained under it, with its output.</p>
<div class="lv" id="lv" role="group" aria-label="Level"></div><div class="two"><div class="list" id="clist"></div><article class="card" id="ccard"></article></div></div></section>
<section class="band def" id="defend"><div class="in"><h2>__DEFH__</h2><p class="sub">__DEFSUB__</p><div class="d2"><div class="sw" id="sw"></div><div class="res" id="res" aria-live="polite"></div></div></div></section>
<section class="band prac" id="practice"><div class="in"><h2>Practice: six missions in your lab</h2><p class="sub">Read the goal and try first. Open the hint only if stuck. Open the commands last.</p><div class="mis" id="mis"></div><div class="boss" id="boss"></div></div></section>
<section class="band ques" id="questions"><div class="in"><h2>Questions: basic to advanced</h2><p class="sub">Five per level. The right answer explains itself.</p>
<div class="score" id="sco" role="group" aria-label="Question level"></div><div class="q" id="quiz"></div>
<h3 style="margin-top:36px">Say it aloud, then open the answer</h3><div class="say" id="say"></div>
<h3 style="margin-top:36px">Where this helps in the Security+ exam (SY0-801)</h3><div class="cert" id="cert"></div></div></section>
<section class="band" id="words"><div class="in"><h2>Words to know</h2><div class="lv"><button id="hidew" aria-pressed="false">Hide meanings and test me</button></div><div class="fam" id="fam"></div>
<p class="foot">__FOOT__</p></div></section>
</main>
<script type="application/json" id="D">__DATA__</script>
<script>
const G=JSON.parse(document.getElementById('D').textContent),$=i=>document.getElementById(i),E=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
/* nav */
$('jump').innerHTML=G.nav.map(n=>`<a href="#${n[0]}" style="background:${n[2]}">${E(n[1])}</a>`).join('');
if(document.fullscreenEnabled){const f=$('full');f.hidden=false;f.onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen().catch(()=>{f.hidden=true});document.addEventListener('fullscreenchange',()=>f.textContent=document.fullscreenElement?'Exit full screen':'Full screen')}
/* scene engine */
let si=0,st=0;
const scn=()=>G.scenes[si];
function drawScene(){const s=scn(),step=s.steps[st];
 $('scen').innerHTML=G.scenes.map((x,i)=>`<button data-sc="${i}" aria-pressed="${i===si}">${E(x.name)}</button>`).join('');
 $('aL').innerHTML=`${E(s.left[0])}<span class="r">${E(s.left[1]||'')}</span>`;
 $('aR').innerHTML=`${E(s.right[0])}<span class="r">${E(s.right[1]||'')}</span>`;
 const mid=step.mid||s.mid;$('aL').classList.toggle('mid',false);
 $('aF').innerHTML=(step.arrows||[]).map(a=>`<div class="ar ${a[0]}">${a[0]==='l'?'← ':''}${E(a[1])}${a[0]==='l'?'':' →'}<span class="s">${E(a[2]||'')}</span></div>`).join('')||'<div style="text-align:center;opacity:.6;font-size:13px">—</div>';
 $('aT').innerHTML=(step.table||[]).map(r=>`<div class="row ${r[2]||''}"><div class="k">${E(r[0])}</div><div class="v">${E(r[1])}</div></div>`).join('');
 $('aT').style.display=(step.table||[]).length?'':'none';
 $('aCmd').textContent=step.cmd||s.cmd||'';$('aCmd').style.display=(step.cmd||s.cmd)?'':'none';
 $('aCap').innerHTML=`<b>Step ${st+1} of ${s.steps.length}.</b> ${E(step.cap)}`;
 const v=$('aVerd');if(step.verd){v.hidden=false;v.className='verd '+step.verd[0];v.textContent=step.verd[1]}else v.hidden=true;
 $('aDots').innerHTML=s.steps.map((_,i)=>`<i class="${i<=st?'on':''}"></i>`).join('');
 $('back').disabled=st===0;$('next').disabled=st===s.steps.length-1;
}
$('scen').onclick=e=>{const b=e.target.closest('[data-sc]');if(!b)return;si=+b.dataset.sc;st=0;drawScene();b.focus()};
$('next').onclick=()=>{if(st<scn().steps.length-1){st++;drawScene()}};
$('back').onclick=()=>{if(st>0){st--;drawScene()}};
$('replay').onclick=()=>{st=0;drawScene()};
drawScene();
/* rule order play (optional) */
if(G.play){const P=G.play;let R=P.rules.map((r,i)=>i),pk=0;
 const hit=(r,k)=>(r.from==='any'||r.from===k.from)&&(r.port==='any'||r.port===k.port);
 const draw=()=>{const k=P.packets[pk];const w=R.findIndex(i=>hit(P.rules[i],k));const act=w<0?P.policy:P.rules[R[w]].act;
  $('pk').innerHTML=P.packets.map((x,i)=>`<button data-p="${i}" aria-pressed="${i===pk}">${E(x.name)}</button>`).join('');
  $('rl').innerHTML=R.map((i,n)=>{const r=P.rules[i];const c=n===w?(r.act==='accept'?'won a':'won d'):(w>=0&&n>w?'skip':'');return `<div class="rr ${c}"><b>${n+1}</b><code>${E(r.text)}</code><button data-u="${n}" aria-label="Move rule ${n+1} up" ${n?'':'disabled'}>↑</button><button data-n="${n}" aria-label="Move rule ${n+1} down" ${n<R.length-1?'':'disabled'}>↓</button></div>`}).join('')+`<div class="rr ${w<0?(P.policy==='accept'?'won a':'won d'):'skip'}"><b>∎</b><code>policy ${P.policy} (when nothing matched)</code></div>`;
  $('pv').className='verd '+(act==='accept'?'good':'bad');$('pv').textContent=`${k.name}: ${act==='accept'?'PASSES':'DROPPED'} by ${w<0?'the default policy':'rule '+(w+1)}.`;
  $('pm').innerHTML=P.packets.map(x=>{const j=R.findIndex(i=>hit(P.rules[i],x));const a=j<0?P.policy:P.rules[R[j]].act;const ok=(a==='accept')===x.want;return `<div class="row ${ok?'ok':'hot'}"><div class="k">${E(x.name)}</div><div class="v">${a==='accept'?'passes':'dropped'} ${ok?'(as intended)':'(WRONG)'}</div></div>`}).join('')};
 $('play').onclick=e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(d.p!==undefined)pk=+d.p;else if(d.u!==undefined){const n=+d.u;[R[n-1],R[n]]=[R[n],R[n-1]]}else if(d.n!==undefined){const n=+d.n;[R[n+1],R[n]]=[R[n],R[n+1]]}else if(b.id==='prs')R=P.rules.map((r,i)=>i);draw()};
 draw()}
/* layers */
$('lay').innerHTML=G.layers.map(l=>`<div class="l" style="--c:${l[2]}"><b>${E(l[0])}</b><div class="d">${E(l[1])}</div></div>`).join('');
/* commands */
const LN=['','Basic','Medium','Advanced'],LC=['','#0f8a4d','#1363d2','#6a35c9'];let cl=1,cc=0;
const cmdsFor=()=>G.cmds.map((c,i)=>[c,i]).filter(x=>x[0].l===cl);
function drawCmds(){$('lv').innerHTML=[1,2,3].map(l=>`<button data-l="${l}" aria-pressed="${l===cl}">${LN[l]}</button>`).join('');
 const list=cmdsFor();if(!list.some(x=>x[1]===cc))cc=list[0][1];
 $('clist').innerHTML=list.map(([c,i])=>`<button data-c="${i}" aria-pressed="${i===cc}">${E(c.t)}</button>`).join('');
 const c=G.cmds[cc];
 $('ccard').innerHTML=`<h3>${E(c.t)}</h3><p class="sub" style="margin-top:4px">${E(c.on)}</p><pre>${c.cmd.replace(/[&<>]/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[x]))}</pre>`+
  `<div class="dec">${c.fl.map(f=>`<div><code>${E(f[0])}</code><span>${E(f[1])}</span></div>`).join('')}</div>`+
  (c.out?`<div class="outp">${E(c.out)}</div>`:'')+(c.note?`<p class="notes">${E(c.note)}</p>`:'');
}
$('lv').onclick=e=>{const b=e.target.closest('[data-l]');if(b){cl=+b.dataset.l;drawCmds();$('lv').querySelector('[aria-pressed=true]').focus()}};
$('clist').onclick=e=>{const b=e.target.closest('[data-c]');if(b){cc=+b.dataset.c;drawCmds();b.focus()}};
drawCmds();
/* defend */
let dsel=0;
function drawDef(){$('sw').innerHTML=G.defend.map((d,i)=>`<button data-d="${i}" aria-pressed="${i===dsel}">${E(d[0])}</button>`).join('');
 const d=G.defend[dsel];$('res').innerHTML=`<h3>${E(d[1])}</h3><p style="margin-top:8px">${E(d[2])}</p>`+(d[3]?`<div class="outp">${E(d[3])}</div>`:'');}
$('sw').onclick=e=>{const b=e.target.closest('[data-d]');if(b){dsel=+b.dataset.d;drawDef();b.focus()}};
drawDef();
/* practice */
const MC=['#0f7a45','#1363d2','#6a35c9','#94552c','#b82424','#0b6f80'];let did={};try{did=JSON.parse(localStorage[G.key+'mis']||'{}')}catch(e){}
$('mis').innerHTML=G.missions.map((m,i)=>`<article class="mi" style="--c:${MC[i]}"><header><i>${i+1}</i><h3>${E(m[0])}</h3><span>${m[1]} min</span></header><div class="b"><p>${E(m[2])}</p><details><summary>Hint</summary><p>${E(m[3])}</p></details><details><summary>Show the commands</summary>${m[4].map(c=>`<code class="do"><em>${E(c[0])}</em>${E(c[1])}</code>`).join('')}</details><div class="fin"><span><b>Done when:</b> ${E(m[5])}</span><button data-m="${i}" aria-pressed="${!!did[i]}">${did[i]?'Done':'Mark done'}</button></div></div></article>`).join('');
$('mis').onclick=e=>{const b=e.target.closest('[data-m]');if(!b)return;const i=b.dataset.m;did[i]=!did[i];b.setAttribute('aria-pressed',did[i]);b.textContent=did[i]?'Done':'Mark done';try{localStorage[G.key+'mis']=JSON.stringify(did)}catch(x){}};
$('boss').innerHTML=`<h3>${E(G.boss[0])} (${G.boss[1]} min)</h3>${E(G.boss[2])}`;
/* questions */
const KC=['#c2571a','#0b6f80','#a3267a'];let ql=1;const got={};
const drawS=()=>{$('sco').innerHTML=[1,2,3].map(l=>`<button data-l="${l}" style="--c:${LC[l]}" aria-pressed="${l===ql}"><b>${LN[l]}</b><span class="pips">${G.Q.map((q,i)=>q[0]===l?`<i class="${got[i]===undefined?'':got[i]?'y':'n'}"></i>`:'').join('')}</span></button>`).join('')};
const drawQ=()=>{drawS();$('quiz').innerHTML=G.Q.map((q,i)=>q[0]!==ql?'':`<div class="qc" style="--c:${LC[ql]}"><h3>${E(q[1])}</h3><div class="o">${q[2].map((o,j)=>`<button data-q="${i}" data-o="${j}" style="--k:${KC[j]}"><i>${'ABC'[j]}</i><span>${E(o)}</span></button>`).join('')}</div><p id="a${i}" aria-live="polite">Pick one.</p></div>`).join('');
 $('say').innerHTML=G.A.filter(a=>a[0]===ql).map(a=>`<details style="--c:${LC[ql]}"><summary>${E(a[1])}</summary><p>${E(a[2])}</p></details>`).join('')};
$('sco').onclick=e=>{const b=e.target.closest('button');if(!b)return;ql=+b.dataset.l;drawQ();$('sco').querySelector('[aria-pressed=true]').focus()};
$('quiz').onclick=e=>{const b=e.target.closest('button');if(!b)return;const i=+b.dataset.q,q=G.Q[i],ok=+b.dataset.o===q[3];if(got[i]===undefined)got[i]=ok;b.className=ok?'yes':'no';$('a'+i).innerHTML=ok?`<b>Right.</b> ${E(q[4])}<small>Security+ ${q[5]}: ${E(G.CERT[q[5]])}</small>`:'Not this one. Try again.';drawS()};
drawQ();
$('cert').innerHTML=Object.entries(G.CERT).map(c=>`<span><b>${c[0]}</b> ${E(c[1])}</span>`).join('');
/* words */
$('fam').innerHTML=G.W.map(f=>`<div style="--c:${f[1]}"><h3>${E(f[0])}</h3>${f[2].map(w=>`<button><b>${E(w[0])}</b>${w[1]?`<small>${E(w[1])}</small>`:''}<span>${E(w[2])}</span></button>`).join('')}</div>`).join('');
$('hidew').onclick=e=>{const h=$('fam').classList.toggle('hide');e.target.setAttribute('aria-pressed',h);e.target.textContent=h?'Show all meanings':'Hide meanings and test me';$('fam').querySelectorAll('.see').forEach(x=>x.classList.remove('see'))};
$('fam').onclick=e=>{const b=e.target.closest('button');if(b)b.classList.toggle('see')};
</script></body></html>"""

def build(spec,out):
    data=dict(nav=spec['nav'],scenes=spec['scenes'],layers=spec['layers'],cmds=spec['cmds'],
              defend=spec['defend'],missions=spec['missions'],boss=spec['boss'],
              Q=spec['Q'],A=spec['A'],CERT=spec['CERT'],W=spec['W'],key=spec['key'])
    s=TPL
    P=spec.get('play')
    if P: data['play']=P
    s=s.replace('__PLAY__','' if not P else f'''<section class="band" id="play"><div class="in"><h2>{E(P['h'])}</h2><p class="sub">{E(P['sub'])}</p><div class="pick" id="pk" role="group" aria-label="Packet"></div><div class="d2"><div><div id="rl"></div><div class="bar"><button id="prs">Reset order</button></div></div><div><div class="verd" id="pv" aria-live="polite" style="margin-top:8px"></div><div class="tbl" id="pm"></div></div></div></div></section>''')
    for k,v in dict(TITLE=spec['title'],SEARCH=spec['search'],CRUMB=spec['crumb'],PREV=spec['prev'],
                    NEXT=spec['next'],H1=spec['h1'],LEAD=spec['lead'],RULE=spec['rule'],
                    LAYH=spec['layh'],LAYSUB=spec['laysub'],DEFH=spec['defh'],DEFSUB=spec['defsub'],
                    FOOT=spec['foot']).items():
        s=s.replace('__%s__'%k,E(v) if k in('TITLE','H1','LEAD','RULE','CRUMB','PREV','NEXT','LAYH','LAYSUB','DEFH','DEFSUB','FOOT') else v)
    s=s.replace('__SEARCH__',E(spec['search']))
    s=s.replace('__DATA__',json.dumps(data,ensure_ascii=False).replace('</','<\\/'))
    open(out,'w').write(s)
    return s
