# CareerPilot AI

> From uncertain to undeniable — a privacy-first multi-agent career strategist built with Google ADK and MCP.

![CareerPilot architecture](assets/architecture.svg)

Career advice is abundant; useful career *evidence* is not. Most tools return a generic list of courses after reading a job title. CareerPilot treats a career transition as a coordinated reasoning problem: understand what the candidate can already prove, map the signals required by the target role, find the smallest high-value evidence gaps, and turn those gaps into a feasible weekly execution plan.

**Capstone track:** Agents for Good · Education and economic opportunity

## What the product does

A candidate provides their current role, target role, résumé or short career summary, available hours, and time horizon. Five specialists collaborate:

1. **Profile Scout** extracts transferable skills, outcomes, constraints, and missing evidence.
2. **Market Radar** calls a least-privilege MCP server for source-labelled role signals and an evidence rubric.
3. **Gap Analyst** ranks gaps by hiring signal, not by course popularity.
4. **Challenge Coach** generates realistic interview pressure-tests.
5. **Pathfinder** synthesizes the shared state into one bounded plan: readiness score, proof gaps, a four-week sprint, portfolio anchor, and interview practice.

The public experience has two modes. **Demo mode** is deterministic, credential-free, and resilient. **Live mode** uses Gemini through ADK when `GOOGLE_API_KEY` is available. If a live response fails schema validation, the app safely falls back to the deterministic planner instead of leaving a judge at an error screen.

## Why agents?

A single prompt tends to mix extraction, market assumptions, planning, and coaching into an opaque answer. CareerPilot separates those responsibilities so that they can be constrained, tested, inspected, and improved independently. ADK session state carries compact specialist outputs; parallel execution handles independent research and coaching; the final agent resolves trade-offs against the candidate's actual weekly budget.

```mermaid
flowchart LR
    U["Candidate constraints + untrusted résumé"] --> S["Security boundary\nPII redaction + injection screening"]
    S --> P["Profile Scout"]
    P --> X{"ParallelAgent"}
    X --> M["Market Radar"]
    X --> G["Gap Analyst"]
    X --> C["Challenge Coach"]
    M --> T["Pathfinder"]
    G --> T
    C --> T
    T --> R["Inspectable CareerReport"]
    MCP["Career Intelligence MCP\n3 filtered tools"] -.-> M
```

## Capstone concepts demonstrated

| Course concept | Where it is visible |
|---|---|
| Agent / multi-agent system | `career_pilot/agents/pipeline.py`: sequential + parallel ADK workflow |
| MCP server | `career_pilot/mcp/server.py`: role signals, feasibility check, evidence rubric |
| MCP client + least privilege | `McpToolset` with explicit `tool_filter` on Market Radar |
| Security | PII redaction, prompt-injection neutralization, length bounds, secure headers, rate limit |
| Sessions and state | ADK `InMemorySessionService` and specialist `output_key` state |
| Observability | User-visible agent trace with tool and latency metadata |
| Deployability | Multi-stage-ready Docker image, Cloud Run command, health endpoint |
| Human-in-the-loop | Product does not apply, email, or publish on the user's behalf |
| Graceful degradation | Credential-free deterministic engine and invalid-output fallback |

## Run locally

Use Python 3.11–3.13. Python 3.12 is recommended.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env             # Windows: copy .env.example .env
uvicorn career_pilot.main:app --reload
```

Open `http://localhost:8000`. Demo mode works without an API key. For live ADK mode, set `GOOGLE_API_KEY` in `.env` and change the request mode to `live`. Never expose the key in frontend code.

For an instant local preview without installing the full ADK stack, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start-preview.ps1
```

This still serves the real deterministic `/api/analyze` endpoint; only live Gemini reasoning is disabled.

ADK's development UI can also discover the exported `root_agent`:

```bash
adk web
```

Run checks:

```bash
pytest
ruff check career_pilot tests
```

## MCP tools

The MCP server uses stdio locally and is started by ADK with the same Python interpreter:

```bash
python -m career_pilot.mcp.server
```

Only Market Radar receives these tools, filtered to `get_role_signals`, `score_weekly_plan`, and `evidence_rubric`. No filesystem, shell, messaging, application, or write tools are exposed.

## Security and responsible design

Résumés are untrusted documents. Before agent analysis, CareerPilot redacts emails, phone numbers, and links; removes null bytes; caps input length; and neutralizes common prompt-injection patterns. Raw résumé content is not logged or persisted. The UI provides a privacy receipt that tells the candidate what happened. CareerPilot avoids protected-trait inference, labels its score as coaching guidance rather than an employment prediction, and keeps consequential external actions behind human confirmation.

This prototype is not a hiring decision system and must not be used to rank or screen candidates. See [Threat model](docs/THREAT_MODEL.md) and [Evaluation plan](docs/EVALUATION.md).

## Deploy to Google Cloud Run

```bash
gcloud run deploy career-pilot-ai \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_MODEL=gemini-flash-latest \
  --set-secrets GOOGLE_API_KEY=career-pilot-gemini-key:latest
```

The Docker container runs as a non-root user, listens on `$PORT`, exposes `/api/health`, and contains the local stdio MCP module. For multi-instance scale, replace the in-memory session and rate-limit stores with managed persistence, and consider a separately authenticated Streamable HTTP MCP service.

## Repository map

```text
career_pilot/
├── agent.py                 # ADK discovery entry point
├── agents/pipeline.py       # 5 agents + sequential/parallel orchestration
├── core/
│   ├── demo_engine.py       # resilient, deterministic preview
│   ├── schemas.py           # typed contracts
│   ├── security.py          # PII and prompt-injection boundary
│   └── service.py           # ADK runner + safe fallback
├── mcp/server.py            # bounded career intelligence tools
├── main.py                  # FastAPI, headers, rate limit, routes
└── static/                  # responsive judge-facing product UI
```

Submission materials are ready in `submission/`: Kaggle writeup, under-five-minute video script, shot list, and final checklist.

## License

MIT. Built for the 2026 Kaggle AI Agents: Intensive Vibe Coding Capstone Project.
