# 4:35 video script

## 0:00–0:25 — Hook

**Visual:** Fast cuts: generic course lists, overwhelmed candidate, then CareerPilot hero.

**Voiceover:**

“Career switchers do not have an advice problem. They have a proof problem. Most tools see a job title and return the same giant course list. But hiring teams do not ask what you watched. They ask: what can you prove? This is CareerPilot AI—a private multi-agent strategy team that turns the experience you already have into the evidence your next role needs.”

## 0:25–0:55 — Problem and user

**Visual:** Fill the demo profile: Business Analyst → Data Scientist, 8 hours/week, 8 weeks.

“Meet Aarav, a business analyst moving into data science. He has SQL, Python automation, and experiment experience, but his résumé frames them as support tasks. He can invest eight hours a week. CareerPilot’s job is not to overwhelm him. It is to find the smallest high-value path from his current proof to his target role.”

## 0:55–1:35 — Architecture

**Visual:** Full-screen architecture diagram. Highlight nodes as they are named.

“CareerPilot is built with Google’s Agent Development Kit. Profile Scout first extracts transferable evidence and constraints from the untrusted résumé. Then three specialists run in parallel: Market Radar calls a custom MCP server for source-labelled role signals; Gap Analyst scores the evidence gap; and Challenge Coach creates realistic interview pressure-tests. Finally, Pathfinder reads their shared session state and produces one constraint-aware plan. Every specialist has a narrow contract, and only Market Radar receives the three filtered, read-only MCP tools.”

## 1:35–2:40 — Product demo

**Visual:** Click “Build my career strategy.” Let the agent mission animation play, then scroll the report.

“Let’s run it. The interface shows which specialist is working, instead of hiding everything behind a typing indicator. In seconds, CareerPilot finds Aarav’s current readiness and, more importantly, shows why. It identifies model evaluation and deployment as higher-value gaps than taking another beginner Python course.

The four-week sprint respects his eight-hour budget. Every week ends in observable proof: a diagnostic, a decision-focused case study, a deployed portfolio anchor, and recorded interview practice.

The project recommendation compounds several signals in one artifact. ‘Decision Lab’ demonstrates experiment reasoning, model evaluation, deployment, and business communication. Challenge Coach connects that work to an interview question: if AUC improves but calibration gets worse, how do you decide whether to ship?”

## 2:40–3:20 — Inspectability and reliability

**Visual:** Agent trace, tool names, privacy receipt; briefly show demo/live note.

“The plan is inspectable. The trace shows each agent, its action, tool, and latency. The privacy receipt shows how the document was handled. CareerPilot also has two honest modes: live mode uses Gemini through ADK; credential-free demo mode uses a deterministic role-aware planner with the exact same typed contract. If a live response fails schema validation, it safely falls back instead of giving the judge an error page.”

## 3:20–4:00 — Security

**Visual:** Code highlights from `security.py`, MCP `tool_filter`, and tests.

“Résumés are untrusted data. Before any agent sees the content, CareerPilot caps its length, strips contact details and links, and neutralizes common prompt-injection patterns. Raw text is not logged or stored. Agents are instructed not to infer protected traits or invent credentials. The MCP server exposes no write, shell, email, or application capability. Automated tests verify redaction, injection handling, plan feasibility, stability, and privacy.”

## 4:00–4:35 — Value and close

**Visual:** Return to result headline, then logo and URL.

“CareerPilot does not promise anyone a job, and its readiness score is not a hiring prediction. It gives people something more useful: a focused plan to create verifiable proof while respecting their real life. Five agents. Three least-privilege MCP tools. One coherent path from uncertain to undeniable. CareerPilot AI—built for economic opportunity, with privacy by design.”

