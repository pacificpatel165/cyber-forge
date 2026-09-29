# AI/ML security spine

AI/ML is not a single module — it runs through every level. Each week's `05-deep-dive.md` carries an "AI/ML angle", and these focused threads land where they fit best. Your NetMind project (AI anomaly detection on network telemetry) is the running example.

## The three faces of AI + security
1. **Defensive ML** — using ML to detect attacks
   - Network intrusion / anomaly detection on telemetry (NetMind data fits directly)
   - Log & event anomaly detection (ties to your Elasticsearch background)
   - User & entity behaviour analytics (UEBA)
   - Malware and phishing classification
2. **AI-augmented SOC** — using LLMs in the workflow
   - Alert triage and enrichment
   - Threat-intel summarisation
   - Detection-as-code and rule generation
3. **Attacking AI** — securing the AI systems themselves
   - Adversarial ML: evasion, model poisoning, model extraction
   - LLM security: prompt injection, indirect injection, RAG poisoning
   - OWASP Top 10 for LLM Applications
   - Agent authorisation and tool-use abuse

## Where the threads land in the roadmap
| Level | AI/ML thread | Hands-on |
| --- | --- | --- |
| 1 | How ML detection differs from signatures | Read a labelled intrusion dataset |
| 2 | ML-based network anomaly detection | Train a simple classifier on captured flows |
| 3 | ML in the SIEM; anomaly detection on logs | Elastic ML jobs on your log data |
| 4 | Securing ML in containers/cloud; model supply chain | Scan a model image; secure an inference endpoint |
| 5 | LLM security + adversarial ML (deep block) | Prompt-injection lab; secure an AI agent |

## Why this is your edge
Networking + Linux + AI + cloud + security in one person is rare. The capstone (`netmind-secure`) is where you show all of it together at architect level.
