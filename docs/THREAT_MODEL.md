# Threat model

| Threat | Boundary / mitigation | Residual risk |
|---|---|---|
| Résumé prompt injection | Treat document as data; pattern neutralization; specialist guardrail | Novel semantic attacks require model-level monitoring |
| PII leakage | Redact email, phone, URL; no raw document logs or persistence | Names may remain to personalize the report |
| Tool overreach | MCP is read/score-only and explicitly filtered to three tools | Remote MCP needs authentication and network policy |
| Hallucinated market claims | Curated role-signal baseline and source labels; uncertain claims must be labelled | Curated data can become stale |
| Invalid model output | Pydantic schema validation and deterministic fallback | Fallback is less personalized than live analysis |
| Resource abuse | Input bounds, rate limit, request validation | In-memory limiter is per instance |
| Employment harm | Coaching-only framing; no ranking; no protected-trait inference | Users can over-trust a readiness score |

The score is a transparent coaching heuristic, not a probability of being hired. CareerPilot must never be used to reject, rank, or screen candidates.

