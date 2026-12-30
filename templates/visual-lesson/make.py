import sys,subprocess,importlib,json,glob,os,re,socket,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE)); import gen
B=str(HERE.parents[1]/'level-2-core-practitioner')
SQ={1:"🟩",2:"🟦",3:"🟪"};NM={1:"Basic",2:"Medium",3:"Advanced"}
for n in range(13,26):
    sp=importlib.import_module(f'w{n}').SPEC; d=glob.glob(f'{B}/week-{n}*')[0]
    srv=None; port=sp.get('server')
    if port:   # web weeks: start the lab app so command outputs are real
        srv=subprocess.Popen([sys.executable,'-B','-m','uvicorn','app:app','--host','127.0.0.1','--port',str(port)],cwd=f'{d}/demo',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for _ in range(50):
            try: socket.create_connection(('127.0.0.1',port),0.2).close(); break
            except OSError: time.sleep(0.2)
        else: raise SystemExit(f'week {n}: app did not start')
    try:
     for c in sp['cmds']:
        if c.pop('run',None):
            r=subprocess.run(['bash','-c',c['cmd']],cwd=d,capture_output=True,text=True)
            o="\n".join(l for l in (r.stdout+(r.stderr if 'Traceback' not in r.stderr else '')).splitlines() if 'Running as user' not in l)
            o=o.rstrip(); assert o and 'command not found' not in o and 'No such file' not in o,(n,c['t'],o,r.stderr[:300]); c['out']=o[:1800]
    finally:
        if srv: srv.terminate(); srv.wait()
    gen.build(sp,f'{d}/visual-lesson.html')
    W=f"Week {n}"
    q=[f"# {W} · Questions","","> [!TIP]","> **Instant answers and a score:** open [`visual-lesson.html`](visual-lesson.html) in a browser or with VS Code **Live Preview**.","","🟩 Basic → 🟦 Medium → 🟪 Advanced. Choose first, then open the key under that level.",""]
    for l in (1,2,3):
        qs=[x for x in sp['Q'] if x[0]==l]; a=[x for x in sp['A'] if x[0]==l]
        q+=[f"## {SQ[l]} {NM[l]}",""]
        for i,x in enumerate(qs,1): q+=[f"**{i}. {x[1]}**",""]+[f"- {'ABC'[j]}) {o}" for j,o in enumerate(x[2])]+[""]
        q+=["**Say it aloud**",""]+[f"{len(qs)+i}. {x[1]}" for i,x in enumerate(a,1)]
        q+=["",f"<details><summary>{SQ[l]} Show {NM[l]} answers</summary>","","| | Answer | Why | Security+ SY0-801 |","|---|---|---|---|"]+[f"| {i} | **{'ABC'[x[3]]}** | {x[4]} | {x[5]} |" for i,x in enumerate(qs,1)]+[""]+[f"{len(qs)+i}. {x[2]}" for i,x in enumerate(a,1)]+["","</details>",""]
    q+=["## 🎯 Security+ (SY0-801) map","","| Objective | Topic |","|---|---|"]+[f"| {k} | {v} |" for k,v in sp['CERT'].items()]+[""]
    open(f'{d}/03-questions.md','w').write("\n".join(q))
    col=['#0f7a45','#1363d2','#6a35c9','#94552c','#b82424','#0b6f80'];sm="🟩🟦🟪🟫🟥🟨";M=sp['missions']
    p=[f"# {W} · Practice: six missions","","> [!CAUTION]","> Use only your own isolated lab (`192.168.56.0/24`) or the sample files.","","```mermaid","flowchart LR"]
    p+=[f'  M{i}["{i}. {m[0]}<br/>{m[1]} min"]' for i,m in enumerate(M,1)]+['  B["Boss: teach it"]',"  "+" --> ".join([f"M{i}" for i in range(1,7)]+["B"])]+[f"  style M{i} fill:{c},color:#fff,stroke:{c}" for i,c in enumerate(col,1)]+["  style B fill:#1b1a17,color:#ffcb2e,stroke:#ffcb2e","```","","Try first. Then the hint. Then the commands.",""]
    for i,m in enumerate(M,1):
        p+=[f"## {sm[i-1]} Mission {i}: {m[0]} ({m[1]} min)","",f"**Goal:** {m[2]}","","<details><summary>💡 Hint</summary>","",m[3],"","</details>","","<details><summary>⌨️ Commands</summary>",""]
        for w,c in m[4]: p+=[f"**{w}**","","```bash",c,"```",""]
        p+=["</details>","",f"- [ ] **Done when:** {m[5]}",""]
    p+=[f"## 🏁 {sp['boss'][0]} ({sp['boss'][1]} min)","",sp['boss'][2],"","- [ ] Done","","## My notes / blockers","","-",""]
    open(f'{d}/04-practice.md','w').write("\n".join(p))
    e=lambda s:s.replace('|','\\|')
    k=[f"# {W} · Command sheet: {len(sp['cmds'])} commands, decoded","","> Interactive version: [`visual-lesson.html`](visual-lesson.html). Lab use only.",""]; lv=0
    for i,c in enumerate(sp['cmds'],1):
        if c['l']!=lv: lv=c['l']; k+=[f"## {SQ[lv]} {NM[lv]}",""]
        k+=[f"### {i} · {c['t']}","",f"**{c['on']}**","","```bash",c['cmd'],"```","","| Part | What it does |","|---|---|"]+[f"| `{e(a)}` | {e(b)} |" for a,b in c['fl']]+[""]
        if c['out']: k+=["<details><summary>Output</summary>","","```text",c['out'],"```","","</details>",""]
        if c['note']: k+=["> [!NOTE]",f"> {c['note']}",""]
    k+=["---","",sp['foot'],""]
    open(f'{d}/06-commands.md','w').write("\n".join(k))
    print(n,len(sp['cmds']),'commands',{x:sum(q[0]==x for q in sp['Q']) for x in (1,2,3)},'scenes',len(sp['scenes']))
