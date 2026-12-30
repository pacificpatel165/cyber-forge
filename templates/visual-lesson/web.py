"""Shared pieces for the web and API weeks (18-22)."""
def c(l,t,on,cmd,fl,run=1,out="",note=""): return dict(l=l,t=t,on=on,cmd=cmd,fl=fl,run=run,out=out,note=note)
T1="Terminal 2, with the lab app running (see Start the app)"
def start(n):
    return c(1,"Start the app","Terminal 1, in the week's demo folder",f"uvicorn app:app --host 127.0.0.1 --port {8000+n}",
      [["uvicorn","the server that runs a FastAPI app"],["app:app","file app.py, object app"],["--host 127.0.0.1","listen on this machine only. Never 0.0.0.0 for this app"],["--port","where it waits"]],run=None,
      out=f"INFO:     Uvicorn running on http://127.0.0.1:{8000+n} (Press CTRL+C to quit)",note="Caution: the app is deliberately vulnerable. Set up the virtual environment first (02-lab.md).")
def test(n):
    return c(3,"Run the proof tests","In the week folder","cd demo && python3 -B test_app.py",[["test_app.py","shows each flaw under /vuln/ and the fix under /safe/"],["-B","do not write cache files"]])
CERT={"2.4":"Vulnerabilities and attack surfaces","4.1":"Hardening and mitigating controls","4.4":"Alerting and monitoring","4.8":"Data sources for investigation"}
NAV=[["stage","Play","#6a35c9"],["layers","Layers","#1363d2"],["commands","Commands","#1b1a17"],["defend","Defend","#0f7a45"],["practice","Practice","#94552c"],["questions","Questions","#b82424"],["words","Words","#0b6f80"]]
FOOT="Command outputs were captured from this week's lab app running on 127.0.0.1 where the lesson was built, not on your machine. Random values such as tokens will differ."
def spec(n,**k):
    k.update(key=f"w{n}",week=n,crumb=f"cyber-forge, Level 2, Week {n}",title=f"Week {n} {k.pop('short')} lesson",
      CERT=CERT,nav=NAV,foot=k.pop('foot',FOOT),server=8000+n)
    return k
def Q(rows): return [[l,q,list(o),a,w,obj] for l,q,o,a,w,obj in rows]
