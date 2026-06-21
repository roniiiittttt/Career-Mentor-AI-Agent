"""Deterministic fallback that keeps the public demo useful without API credentials."""

from __future__ import annotations

import hashlib
import re
from uuid import uuid4

from career_pilot.core.schemas import (
    AgentTrace,
    CareerReport,
    CareerRequest,
    Evidence,
    SkillGap,
    SprintTask,
)
from career_pilot.core.security import sanitize_resume


ROLE_PLAYBOOKS: dict[str, dict[str, object]] = {
    "data scientist": {
        "skills": [
            ("Python & SQL", 82, "Foundation for analysis and production workflows"),
            ("Statistics & experiments", 76, "Needed to turn correlation into decisions"),
            ("Machine learning", 80, "Core model design and evaluation signal"),
            ("MLOps & deployment", 68, "Separates notebooks from business-ready systems"),
        ],
        "project": "Decision Lab — Experiment Intelligence Copilot",
        "artifact": "Deployed experiment-analysis app with model card and impact memo",
        "questions": [
            "A model improves AUC but hurts calibration. How would you decide whether to ship it?",
            "Design an experiment for a recommendation change with network effects.",
            "Tell me about a time messy data changed your original conclusion.",
        ],
    },
    "product manager": {
        "skills": [
            ("Product discovery", 82, "Turns ambiguous needs into a sharp problem"),
            ("Metrics & experimentation", 78, "Connects product choices to measurable value"),
            ("Prioritization", 75, "Makes trade-offs credible under constraints"),
            ("Technical fluency", 66, "Improves feasibility decisions and team trust"),
        ],
        "project": "SignalMap — AI Voice-of-Customer Workbench",
        "artifact": "Interactive prototype, PRD, metric tree, and experiment plan",
        "questions": [
            "Pick a product you love. What would you remove, and why?",
            "Activation dropped 12% after launch. Walk me through your investigation.",
            "Describe a decision where you changed your mind because of evidence.",
        ],
    },
    "software engineer": {
        "skills": [
            ("Data structures", 76, "Required signal for interview problem solving"),
            ("System design", 80, "Demonstrates reasoning at production scale"),
            ("Testing & reliability", 72, "Shows ownership beyond the happy path"),
            ("Cloud delivery", 67, "Converts code into an operable product"),
        ],
        "project": "QueueCraft — Resilient Job Orchestration Platform",
        "artifact": "Load-tested service with tracing dashboard and architecture ADRs",
        "questions": [
            "Design a notification service that handles sudden 100x traffic spikes.",
            "How would you debug rising p99 latency with no error-rate increase?",
            "Tell me about a technical trade-off you documented and defended.",
        ],
    },
    "ux designer": {
        "skills": [
            ("User research", 80, "Grounds the work in observed human needs"),
            ("Interaction design", 82, "Translates insight into coherent flows"),
            ("Design systems", 70, "Demonstrates consistency at product scale"),
            ("Outcome storytelling", 75, "Makes the portfolio show impact, not decoration"),
        ],
        "project": "AccessPath — Inclusive Public-Service Navigator",
        "artifact": "Tested prototype, research synthesis, and accessibility audit",
        "questions": [
            "Show a project where research invalidated your first design direction.",
            "How do you measure whether an onboarding redesign is actually better?",
            "Walk me through an accessibility compromise you refused to make.",
        ],
    },
}

DEFAULT_PLAYBOOK = ROLE_PLAYBOOKS["software engineer"]


def _playbook_for(role: str) -> dict[str, object]:
    normalized = role.lower()
    for key, value in ROLE_PLAYBOOKS.items():
        if key in normalized or normalized in key:
            return value
    return DEFAULT_PLAYBOOK


def _candidate_name(resume: str) -> str:
    first_line = resume.strip().splitlines()[0].strip() if resume.strip() else ""
    if first_line and len(first_line) < 42 and re.fullmatch(r"[A-Za-z][A-Za-z .'-]+", first_line):
        return first_line.split()[0]
    return "Future Builder"


def build_demo_report(payload: CareerRequest) -> CareerReport:
    sanitized = sanitize_resume(payload.resume_text)
    playbook = _playbook_for(payload.target_role)
    text = sanitized.text.lower()
    digest = int(hashlib.sha256(f"{payload.current_role}|{payload.target_role}|{text}".encode()).hexdigest()[:8], 16)
    base = min(72, 38 + int(payload.experience_years * 4) + min(len(text) // 220, 14))

    gaps: list[SkillGap] = []
    skill_rows = playbook["skills"]
    assert isinstance(skill_rows, list)
    for index, (skill, target, why) in enumerate(skill_rows):
        keywords = skill.lower().replace("&", " ").split()
        mentions = sum(1 for keyword in keywords if len(keyword) > 3 and keyword in text)
        current = min(target - 4, base - index * 5 + mentions * 12 + (digest % 5))
        gap_size = target - current
        gaps.append(
            SkillGap(
                skill=skill,
                current=max(24, current),
                target=target,
                priority="Critical" if gap_size >= 28 else "High" if gap_size >= 16 else "Medium",
                why=why,
            )
        )

    readiness = round(sum(item.current / item.target for item in gaps) / len(gaps) * 100)
    weekly = payload.weekly_hours
    sprint = [
        SprintTask(week=1, title=f"Map the {gaps[0].skill} baseline", outcome="Complete one diagnostic and publish a gap log", hours=max(2, weekly // 3), status="Start here"),
        SprintTask(week=2, title=f"Build proof in {gaps[1].skill}", outcome="Ship a compact case study with decisions and evidence", hours=max(3, weekly // 2)),
        SprintTask(week=3, title="Create the portfolio anchor", outcome=str(playbook["artifact"]), hours=max(4, weekly - 2)),
        SprintTask(week=4, title="Run the interview feedback loop", outcome="Record two mocks, score answers, and rewrite weak stories", hours=max(3, weekly // 2)),
    ]

    safety = ["Resume processed in memory; raw text is not stored."]
    if sanitized.redactions:
        safety.append(f"Redacted {sanitized.redactions} direct identifier(s) before agent analysis.")
    if sanitized.injection_signals:
        safety.append(f"Neutralized {sanitized.injection_signals} untrusted instruction pattern(s).")
    safety.append("No external action is taken without explicit human confirmation.")

    project_name = str(playbook["project"])
    return CareerReport(
        request_id=f"cp_{uuid4().hex[:10]}",
        candidate_name=_candidate_name(payload.resume_text),
        target_role=payload.target_role,
        readiness_score=readiness,
        readiness_delta=min(24, 8 + payload.timeline_weeks),
        headline=f"You are closer to {payload.target_role} than your résumé currently proves.",
        summary=f"Your fastest path is not another broad course. It is a {payload.timeline_weeks}-week evidence sprint that closes the two highest-signal gaps and turns the work into interview stories.",
        strengths=[
            f"Transferable experience from {payload.current_role}",
            "A concrete target with a realistic weekly commitment",
            "Existing evidence that can be reframed around outcomes",
        ],
        gaps=gaps,
        sprint=sprint,
        portfolio_project={
            "name": project_name,
            "brief": f"Build a focused product that proves {gaps[0].skill}, {gaps[1].skill}, and end-to-end ownership in one coherent story.",
            "deliverable": str(playbook["artifact"]),
            "signals": ["Problem framing", "Technical depth", "Measured outcome", "Clear trade-offs"],
        },
        interview_questions=list(playbook["questions"]),
        market_evidence=[
            Evidence(label="Most valuable proof", value="Shipped work + measured outcome", source="Role signal library via MCP"),
            Evidence(label="Recommended cadence", value=f"{weekly} focused hours / week", source="Constraint planner"),
            Evidence(label="Plan horizon", value=f"{payload.timeline_weeks} weeks", source="Candidate goal"),
        ],
        agent_trace=[
            AgentTrace(agent="Profile Scout", action="Mapped transferable evidence", tool="secure_resume_reader", duration_ms=620),
            AgentTrace(agent="Market Radar", action="Retrieved role signals", tool="career_market_mcp", duration_ms=810),
            AgentTrace(agent="Gap Analyst", action="Scored skill evidence", tool="evidence_matrix", duration_ms=540),
            AgentTrace(agent="Pathfinder", action="Optimized weekly sprint", tool="constraint_planner", duration_ms=490),
            AgentTrace(agent="Challenge Coach", action="Generated role-specific mocks", tool="question_bank", duration_ms=360),
        ],
        safety_notes=safety,
        mode="demo",
    )

