#!/usr/bin/env python3
"""
NetMind AI — threat model as code (pytm).

Models the detect -> diagnose -> propose -> APPROVE -> execute write-back loop:
the path where an LLM's output can change a real network device. Run it to
regenerate the data-flow diagram and the STRIDE threat report (see README /
02-lab.md). The whole security argument lives at ONE dashed line: the human
approval gate between the (untrusted) AI layer and the device write-back.

    ./netmind_tm.py --dfd    | dot -Tpng -o out/dfd.png
    ./netmind_tm.py --report docs/basic_template.md | pandoc -f markdown -t html > out/report.html
    ./netmind_tm.py --list                      # every threat pytm knows

Note on the LLM: newer pytm (master) has a dedicated `LLM` element. To stay
runnable on the pip release we model Ollama as a Server flagged untrusted;
swap to `LLM(...)` if your pytm version has it.
"""
from pytm import TM, Actor, Server, Datastore, Dataflow, Boundary, Data, Classification

tm = TM("NetMind AI — write-back loop")
tm.description = (
    "Closed-loop network AIOps: gNMI telemetry -> anomaly detection -> "
    "LLM diagnosis (RAG) -> remediation proposal -> human approval gate -> "
    "NETCONF/JSON-RPC config push to Nokia SR Linux devices."
)
tm.isOrdered = True
tm.mergeResponses = True

# ---------------------------------------------------------------- trust boundaries
# A boundary is drawn wherever the level of trust CHANGES. These are the lines
# every dataflow that crosses them must be interrogated against.
internet     = Boundary("External / Internet")
device_plane = Boundary("Device management plane (SR Linux :57400)")
observ       = Boundary("Observability plane")
ai_layer     = Boundary("AI layer (treated as UNTRUSTED)")
gate         = Boundary("Human approval gate")          # the load-bearing boundary
writeback    = Boundary("Config write-back")

# ---------------------------------------------------------------- data definitions
telemetry  = Data("gNMI interface telemetry", classification=Classification.SENSITIVE)
proposal   = Data("Proposed NETCONF config change", classification=Classification.SENSITIVE)
approved   = Data("Approved config change", classification=Classification.RESTRICTED)
audit      = Data("Audit record (who/what/when)", classification=Classification.RESTRICTED)

# ---------------------------------------------------------------- external entities
approver = Actor("Network operator / approver")
approver.inBoundary = internet

ext_llm = Server("External LLM API (Groq/Gemini, optional)")
ext_llm.inBoundary = internet
ext_llm.isHardened = False

# ---------------------------------------------------------------- the device
srl = Server("Nokia SR Linux device (srl1/srl2)")
srl.inBoundary = device_plane
srl.protocol = "gNMI / NETCONF / JSON-RPC"
srl.port = 57400
srl.isHardened = False
# Honest finding from NetMind's own journal: local AAA cannot scope per-leaf,
# so the push credential is broader than remediation strictly needs.
srl.usesSessionTokens = False

# ---------------------------------------------------------------- observability plane
gnmic = Server("gnmic collector")
gnmic.inBoundary = observ
gnmic.port = 9804

prom = Datastore("Prometheus TSDB")
prom.inBoundary = observ
prom.storesSensitiveData = True

tel_file = Datastore("telemetry jsonl (bind-mounted)")
tel_file.inBoundary = observ
tel_file.storesSensitiveData = True

# ---------------------------------------------------------------- AI layer (UNTRUSTED)
anomaly = Server("Anomaly detector (z-score)")
anomaly.inBoundary = ai_layer

chroma = Datastore("Chroma vector store (RAG corpus)")
chroma.inBoundary = ai_layer
chroma.storesSensitiveData = True
chroma.isHardened = False          # :8000 REST, no auth today -> RAG poisoning surface

ollama = Server("Diagnosis LLM (Ollama / Llama 3.1 8B)")
ollama.inBoundary = ai_layer
ollama.isHardened = False          # the untrusted brain, by design

diag = Server("Diagnosis assistant")
diag.inBoundary = ai_layer

proposer = Server("Remediation proposer")
proposer.inBoundary = ai_layer

# ---------------------------------------------------------------- the gate + write-back
sec_gate = Server("Security gate (human approval, default-deny)")
sec_gate.inBoundary = gate

audit_log = Datastore("Immutable append-only audit log")
audit_log.inBoundary = gate
audit_log.storesSensitiveData = True
audit_log.isWriteOnlyFromSource = True   # append-only is the anti-repudiation control

executor = Server("Config-push executor (scoped credential)")
executor.inBoundary = writeback

# ---------------------------------------------------------------- data flows
# Each flow names its data, protocol, and whether it is authenticated/encrypted.
# Flows that cross a boundary unauthenticated/unencrypted are where STRIDE bites.

f1 = Dataflow(srl, gnmic, "gNMI telemetry stream")
f1.protocol = "gRPC/gNMI"; f1.data = telemetry; f1.dstPort = 9804

f2 = Dataflow(gnmic, tel_file, "write telemetry jsonl")
f2.protocol = "file"; f2.data = telemetry

f3 = Dataflow(prom, gnmic, "scrape /metrics")
f3.protocol = "HTTP"; f3.dstPort = 9804; f3.data = telemetry

f4 = Dataflow(anomaly, prom, "PromQL baseline + rate")
f4.protocol = "HTTP/PromQL"; f4.dstPort = 9090; f4.data = telemetry

f5 = Dataflow(anomaly, diag, "anomaly event")
f5.protocol = "internal"; f5.data = telemetry

f6 = Dataflow(diag, chroma, "RAG retrieve (runbooks/incidents)")
f6.protocol = "HTTP"; f6.dstPort = 8000; f6.data = Data("retrieved context")

f7 = Dataflow(diag, prom, "hybrid PromQL for the window")
f7.protocol = "HTTP/PromQL"; f7.dstPort = 9090; f7.data = telemetry

f8 = Dataflow(diag, ollama, "prompt: context + metrics -> diagnosis")
f8.protocol = "HTTP"; f8.dstPort = 11434; f8.data = Data("LLM prompt (context)")

f8b = Dataflow(diag, ext_llm, "OPTIONAL: prompt to external LLM provider")
f8b.protocol = "HTTPS"; f8b.data = Data("LLM prompt (may contain config/topology)")
f8b.isEncrypted = True

f9 = Dataflow(diag, proposer, "diagnosis -> draft remediation")
f9.protocol = "internal"; f9.data = proposal

f10 = Dataflow(proposer, sec_gate, "submit proposed change")
f10.protocol = "internal"; f10.data = proposal

f11 = Dataflow(approver, sec_gate, "approve / reject decision")
f11.protocol = "CLI/HTTPS"; f11.data = Data("approval decision")

f12 = Dataflow(sec_gate, audit_log, "append proposal + decision")
f12.protocol = "file/append"; f12.data = audit

f13 = Dataflow(sec_gate, executor, "release APPROVED change only")
f13.protocol = "internal"; f13.data = approved

f14 = Dataflow(executor, srl, "NETCONF/JSON-RPC config push (scoped cred)")
f14.protocol = "NETCONF/JSON-RPC"; f14.dstPort = 57400; f14.data = approved

f15 = Dataflow(executor, srl, "verify against real device state")
f15.protocol = "NETCONF/JSON-RPC"; f15.dstPort = 57400; f15.data = Data("post-change state")

f16 = Dataflow(executor, audit_log, "append execution result")
f16.protocol = "file/append"; f16.data = audit

if __name__ == "__main__":
    tm.process()
