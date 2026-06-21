"""Local MCP server exposing bounded, source-labelled career intelligence tools."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("career-market-intelligence")

ROLE_SIGNALS = {
    "data scientist": ["Python/SQL", "statistics", "experimentation", "ML evaluation", "deployment"],
    "product manager": ["discovery", "prioritization", "metric design", "experimentation", "stakeholder influence"],
    "software engineer": ["problem solving", "system design", "testing", "reliability", "delivery"],
    "ux designer": ["research", "interaction design", "accessibility", "design systems", "outcome storytelling"],
}


@mcp.tool()
def get_role_signals(target_role: str) -> dict:
    """Return curated hiring signals for a target role with provenance metadata."""
    role = target_role.lower().strip()
    match = next((key for key in ROLE_SIGNALS if key in role or role in key), "software engineer")
    return {
        "target_role": match,
        "signals": ROLE_SIGNALS[match],
        "source": "CareerPilot curated role-signal library v1",
        "confidence": "curated-baseline",
    }


@mcp.tool()
def score_weekly_plan(weekly_hours: int, task_hours: list[int]) -> dict:
    """Check whether a proposed plan respects the candidate's stated time budget."""
    safe_budget = max(2, min(40, weekly_hours))
    overloaded = [index + 1 for index, hours in enumerate(task_hours) if hours > safe_budget]
    return {
        "feasible": not overloaded,
        "weekly_budget": safe_budget,
        "overloaded_weeks": overloaded,
        "recommendation": "Reduce scope before adding learning" if overloaded else "Plan fits the stated constraint",
    }


@mcp.tool()
def evidence_rubric() -> dict:
    """Return the transparent rubric used to score portfolio evidence."""
    return {
        "dimensions": {
            "problem_clarity": 20,
            "technical_or_craft_depth": 25,
            "decision_quality": 25,
            "measured_outcome": 20,
            "communication": 10,
        },
        "note": "Scores guide coaching; they are not employment predictions.",
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")

