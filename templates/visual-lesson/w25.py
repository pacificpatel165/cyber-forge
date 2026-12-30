from web import c, NAV, Q
C={"1":"General Security Concepts","4":"Security Operations","5":"Security Program Management and Oversight"}
L="Run in the week folder"; D="python3 -B demo/countdown.py"
SPEC=dict(key="w25",week=25,title="Week 25 exam window lesson",
search="Week 25 visual lesson: booking the Security+ exam, final week plan, exam day, lessons learned and the next level.",
crumb="cyber-forge, Level 2, Week 25",prev="Week 24 (Security+ review)",next="Level 3 (offence and defence)",h1="Calm, rested, ready",
lead="Nothing new in the last days. Check the logistics, keep the routine, then write down what you learned.",
rule="Check the current booking, ID and online-testing rules on the official pages before you rely on this list.",
scenes=[
 dict(name="1. Countdown",left=["Today",""],right=["Exam day",""],steps=[
  dict(cap="Put the date in, and the plan falls into place.",arrows=[["r","pick a date",""]],table=[["4 weeks","full mock",""],["1 week","third mock",""]],cmd=f"{D} 2027-04-15"),
  dict(cap="Two days before: light review and logistics.",arrows=[["warn","no new topics",""]],table=[["ID","as the booking says",""],["Online exam","run the system check",""]]),
  dict(cap="The day before: rest.",arrows=[["l","sleep",""]],table=[["Goal","clear head","ok"]],verd=["good","Tired people misread questions."]),
 ]),
 dict(name="2. In the room",left=["You",""],right=["90 minutes",""],steps=[
  dict(cap="Read the last line of the question first, then the story.",arrows=[["r","what is asked?",""]],table=[["Key word","BEST / FIRST / MOST",""]]),
  dict(cap="Flag long ones and move on.",arrows=[["warn","flag",""]],table=[["Time check","about half done at 45 minutes",""]]),
  dict(cap="Use the last minutes for flagged items. Leave no blanks.",arrows=[["l","review",""]],table=[["Blanks","0","ok"]]),
 ]),
 dict(name="3. After",left=["Result",""],right=["Next step",""],steps=[
  dict(cap="Pass or not, write the same day what helped and what did not.",arrows=[["r","notes.md",""]],table=[["Keep","what worked",""],["Change","one habit",""]]),
  dict(cap="Not passed: the score report shows weak areas. Plan from them and check the retake rules.",arrows=[["warn","plan again",""]],table=[["Source","score report",""]],verd=["good","A result is information, not a verdict on you."]),
 ]),
],
layh="Ready on four fronts",laysub="Check each.",
layers=[["Knowledge","Mocks steady above your target.","#6a35c9"],["Logistics","Booking, ID, place or system check.","#1363d2"],["Body","Sleep, food, water.","#0f7a45"],["After","Notes, repo, next level.","#94552c"]],
cmds=[
 c(1,"Count the days",L,f"{D} 2027-04-15",[["2027-04-15","your date, year-month-day"]]),
 c(2,"See your progress table","Run in the repo folder","grep -E '^\\| [12] ' PROGRESS.md",[["-E","pattern search"],["^\\| [12]","rows of levels 1 and 2"]],run=None),
 c(3,"Count what is still open","Run in the repo folder","grep -c 'In progress' PROGRESS.md",[["-c","count matching lines"]],run=None),
],
defh="Protect the day",defsub="Pick one.",
defend=[["Book early","A date focuses work","Choose it once mocks are steady.",""],["Backup plan","Know the reschedule rule","Read it when you book.",""],["Online exam","Test the computer and room","Do the system check on the same machine and network.",""],["No dumps","Never use leaked questions","It breaks the candidate agreement and teaches nothing.",""]],
missions=[
 ["Set the date",5,"Run the countdown for your date.","Plan says April 2027.",[["Week folder",f"{D} 2027-04-15"]],"Dates are in your calendar."],
 ["Booking check",15,"Read the official booking and ID rules.","comptia.org.",[["Browser","comptia.org"]],"You know what to bring."],
 ["Final mock",45,"Exam conditions.","Week 24 mock.",[["Browser","open ../week-24-security-plus-review/mock-exam.html"]],"Score noted."],
 ["One page",20,"Put your weakest ten facts on one page.","From the error log.",[["Paper","fact : why"]],"It fits one page."],
 ["Rest",10,"Plan the evening before.","No screens late.",[["Calendar","sleep time"]],"Written down."],
 ["Lessons note",15,"After the exam, write it up.","Use notes.md.",[["notes.md","what helped, what to change"]],"Committed to the repo."]],
boss=["Boss level: share it",20,"Write a short note for the next learner: three things that helped."],
Q=Q([(1,"Last week should focus on...",("review of weak points","a new subject","nothing at all"),0,"Consolidate.","1"),(1,"A blank answer...",("cannot score","is safe","adds time"),0,"Answer all.","1"),(1,"SY0-801 length?",("90 minutes","3 hours","30 minutes"),0,"Up to 90 questions.","1"),(1,"A long task early on?",("flag it and return","stay until done","quit"),0,"Protect your time.","1"),(1,"Before an online exam...",("run the system check","change computers on the day","use work VPN"),0,"Avoid surprises.","1"),
 (2,"Leaked exam dumps are...",("against the rules","fine","required"),0,"Do not use them.","5"),(2,"A failed attempt tells you...",("which areas to work on","to stop","nothing"),0,"Use the report.","1"),(2,"Read first?",("what is being asked","the longest answer","option D"),0,"Then the scenario.","1"),(2,"Which is a key word?",("FIRST","the","a"),0,"It changes the answer.","1"),(2,"Certification shows...",("a baseline of knowledge","mastery of everything","a job guarantee"),0,"Pair it with your labs.","5"),
 (3,"A lessons-learned note is like...",("the last step of incident response","a firewall rule","a hash"),0,"Improve the next cycle.","4"),(3,"To keep knowledge after the exam...",("keep using it in labs","delete notes","avoid review"),0,"Use it or lose it.","4"),(3,"Your repo shows an employer...",("work you can explain","only a score","nothing"),0,"Evidence.","5"),(3,"Before posting notes publicly...",("remove secrets and personal data","add passwords","include exam questions"),0,"Share safely.","5"),(3,"Exam content may be...",("not shared, as agreed","posted freely","sold"),0,"Candidate agreement.","5")]),
A=[[1,"Your one-page sheet holds?","Facts you keep missing."],[2,"What if you freeze?","Breathe, flag, move on, return."],[3,"After passing?","Keep the labs going and start Level 3."]],
CERT=C,
W=[["Booking","#6a35c9",[["voucher","","Pays for one attempt."],["proctor","","Watches the exam."],["system check","","Tests your computer."],["ID","","As the booking requires."]]],["In the room","#1363d2",[["flag","","Mark to revisit."],["PBQ","Performance-Based Question","A task."],["scaled score","","100 to 900."],["pacing","","Watching time."]]],["After","#0f7a45",[["score report","","Weak areas."],["retake","","Another attempt."],["renewal","","Keeping it valid."],["CE","Continuing Education","Credits for renewal."]]],["Habits","#94552c",[["rest","","Sleep before."],["routine","","Same each day."],["review","","Short and often."],["share","","Teach others."]]]],
nav=NAV,foot="Exam length and score are from CompTIA's page, checked 30 December 2026. Check booking and identification rules yourself.")
