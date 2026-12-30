from web import c, NAV, Q
C={"1":"General Security Concepts 16%","2":"Threats, Vulnerabilities, and Attacks 24%","3":"Security Architecture 19%","4":"Security Operations 27%","5":"Security Program Management and Oversight 14%"}
S="python3 -B demo/study_plan.py"; L="Run in the week folder"
SPEC=dict(key="w24",week=24,title="Week 24 Security+ review lesson",
search="Week 24 visual lesson: Security+ SY0-801 review, domain weights, how to read questions, timed mock exam, study plan.",
crumb="cyber-forge, Level 2, Week 24",prev="Week 23 (vulnerability management)",next="Week 25 (exam window)",h1="Practise the way you will be tested",
lead="Security+ SY0-801: at most 90 questions in 90 minutes, passing score 750 on a scale of 100 to 900. Study by weight and by weakness.",
rule="Do the mock exam first: open mock-exam.html. It shows where to spend your hours.",
scenes=[
 dict(name="1. Five domains",left=["Your hours",""],right=["Exam weight",""],steps=[
  dict(cap="Security Operations is the biggest, then Threats.",arrows=[["r","4 Operations 27%",""],["r","2 Threats 24%",""]],table=[["3 Architecture","19%",""],["1 General","16%",""],["5 Program management","14%",""]]),
  dict(cap="Weight alone is not enough. A weak small domain can cost more than a strong big one.",arrows=[["warn","weight x weakness",""]],table=[["Example command","40 hours, five scores",""]],cmd=f"{S} 40 70 55 65 60 80",verd=["good","Spend where marks are missing."]),
 ]),
 dict(name="2. Read the question",left=["Question","scenario"],right=["Answer","one best"],steps=[
  dict(cap="Find the key word: BEST, FIRST, MOST likely, LEAST.",arrows=[["r","underline it",""]],table=[["Example","Which should be done FIRST?",""]]),
  dict(cap="Find the constraint: cost, no downtime, legacy device, remote users.",arrows=[["r","constraint",""]],table=[["Example","the device cannot be patched","hot"]]),
  dict(cap="Remove answers that break the constraint, then pick.",arrows=[["bad","patch it",""],["r","segment it",""]],table=[["Answer","isolate on its own network","ok"]],verd=["good","Many wrong answers are true statements that do not fit."]),
 ]),
 dict(name="3. Manage time",left=["Start",""],right=["Finish",""],steps=[
  dict(cap="About one minute per question. Performance-based questions take longer.",arrows=[["r","90 min",""]],table=[["Long tasks","flag and return",""]]),
  dict(cap="Answer everything. A blank cannot score.",arrows=[["warn","no blanks",""]],table=[["Flagged","review at the end","ok"]]),
 ]),
],
layh="How your repo maps to the domains",laysub="Weeks you already have.",
layers=[["1 General","Weeks 4 and 5: cryptography and PKI (Public Key Infrastructure). Week 7: authentication.","#6a35c9"],["2 Threats","Weeks 10, 13 to 15, 19, 20.","#b82424"],["3 Architecture","Weeks 16 and 17: zones, VPN.","#1363d2"],["4 Operations","Weeks 9, 11, 12, 21 to 23.","#0f7a45"],["5 Program","Week 2 (risk thinking). Governance, compliance and third-party risk need extra study: the weakest area in this repo.","#94552c"]],
cmds=[
 c(1,"Plan your hours",L,f"{S} 40 70 55 65 60 80",[["40","total study hours"],["70 55 65 60 80","your score per domain, 1 to 5"]]),
 c(1,"Read all your own notes","Run in the repo folder","grep -c . level-*/week-*/notes.md | head -8",[["-c .","count non-empty lines per file"],["head -8","first eight files"]],run=None),
 c(1,"Find a topic across weeks","Run in the repo folder","grep -ril 'segmentation' level-*/week-*/01-theory.md",[["-r","search folders"],["-i","ignore letter case"],["-l","file names only"]],run=None),
 c(2,"Re-run a lab check","Run in the week 19 demo folder","python3 -B test_app.py",[["test_app.py","quick proof that the idea still makes sense to you"]],run=None),
 c(3,"A plan when one domain is weak",L,f"{S} 30 80 80 80 80 40",[["40 in domain 5","the weak one gets more hours"]]),
],
defh="Habits that score",defsub="Pick one.",
defend=[["Timed mocks","Practise under pressure","Three before the exam.",""],["Error log","Write why you were wrong","One line each: the concept, not the question.",""],["Spaced review","Little and often","Revisit weak items after 1, 3 and 7 days.",""],["Teach it","Explain aloud","Gaps show at once.",""],["Official objectives","The source of truth","Download them from CompTIA and tick each one.",""]],
missions=[
 ["Baseline mock",45,"Sit mock-exam.html without notes.","Timer on.",[["Browser","open mock-exam.html"]],"Five domain scores written down."],
 ["Build the plan",10,"Turn scores into hours.","study_plan.py",[["Week folder",f"{S} 40 70 55 65 60 80"]],"Hours per domain in your calendar."],
 ["Tick objectives",30,"Download the objectives and mark green, amber, red.","From comptia.org.",[["Browser","comptia.org, Security+ V8"]],"Every objective has a colour."],
 ["Governance sprint",40,"Cover domain 5 basics.","Policy, risk register, third parties, audits.",[["Paper","risk : owner : treatment : review"]],"One sample register."],
 ["Error log",15,"Explain each wrong mock answer.","Name the concept.",[["notes.md","concept : why I missed it"]],"No entry says 'careless' only."],
 ["Second mock",45,"Repeat after a week.","Compare domains.",[["Browser","open mock-exam.html"]],"Weak domains improved."]],
boss=["Boss level: teach it",20,"Teach your weakest objective to someone in ten minutes."],
Q=Q([(1,"Passing score of SY0-801?",("750 out of 900","70 percent","600 out of 900"),0,"A scaled score, not a percentage.","1"),(1,"Largest domain?",("Security Operations","General Concepts","Program Management"),0,"27 percent.","4"),(1,"Unanswered question?",("cannot score","gets half","is removed"),0,"Always answer.","1"),(1,"CIA stands for...",("confidentiality, integrity, availability","control, identity, access","cipher, inspect, audit"),0,"The base of the field.","1"),(1,"MFA uses...",("two or more kinds of factor","two passwords","one long key"),0,"Different kinds.","4"),
 (2,"A control that only detects is...",("detective","preventive","physical only"),0,"Name the function.","1"),(2,"Legacy device cannot be patched. BEST?",("isolate it","ignore it","publish it"),0,"Compensating control.","3"),(2,"FIRST in incident response after detection?",("analyse and confirm","write the final report","buy tools"),0,"Know what you face.","4"),(2,"Risk register holds...",("risks, owners, treatment","passwords","source code"),0,"Domain 5.","5"),(2,"Phishing by voice is...",("vishing","smishing","tailgating"),0,"Smishing is by text.","2"),
 (3,"Which gives non-repudiation?",("digital signature","shared password","checksum alone"),0,"Only the signer has the key.","1"),(3,"RTO is...",("how quickly to restore","how much data may be lost","a scan type"),0,"RPO is about data loss.","3"),(3,"ALE equals...",("SLE times ARO","SLE plus ARO","asset times 2"),0,"Annual loss expectancy.","5"),(3,"A right-to-audit clause helps with...",("third-party risk","DNS","encryption speed"),0,"Supplier assurance.","5"),(3,"Impossible travel is found by...",("monitoring sign-ins","patching","hashing"),0,"Behaviour analytics.","4")]),
A=[[1,"RTO against RPO?","Time to restore against how much data you can lose."],[2,"SLE, ARO, ALE?","Loss per event, events per year, expected loss per year."],[3,"Zero trust in one line?","No access is trusted by location; verify each request."]],
CERT=C,
W=[["Exam","#6a35c9",[["SY0-801","","Current Security+ exam."],["PBQ","Performance-Based Question","A task, not a choice."],["objective","","One listed skill."],["mock","","Practice exam."]]],
 ["Recovery","#1363d2",[["RTO","Recovery Time Objective","Time to restore."],["RPO","Recovery Point Objective","Data you may lose."],["BIA","Business Impact Analysis","What matters most."],["DR","Disaster Recovery","Getting back."]]],
 ["Risk sums","#0f7a45",[["SLE","Single Loss Expectancy","One event."],["ARO","Annualised Rate of Occurrence","How often."],["ALE","Annualised Loss Expectancy","Per year."],["AV","Asset Value","Worth."]]],
 ["Governance","#94552c",[["policy","","What must happen."],["SOW","Statement of Work","Agreed job."],["SLA","Service Level Agreement","Promised level."],["audit","","Independent check."]]]],
nav=NAV,foot="Exam facts and domain weights are from CompTIA's Security+ V8 page, checked 30 December 2026. Practice questions are original and are not real exam questions.")
