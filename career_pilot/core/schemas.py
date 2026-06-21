from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class CareerRequest(BaseModel):
    """Validated, intentionally small payload accepted by the career pipeline."""

    current_role: str = Field(min_length=2, max_length=80)
    target_role: str = Field(min_length=2, max_length=80)
    experience_years: float = Field(default=1, ge=0, le=50)
    weekly_hours: int = Field(default=8, ge=2, le=40)
    timeline_weeks: int = Field(default=8, ge=2, le=24)
    resume_text: str = Field(default="", max_length=12_000)
    goal: str = Field(default="Become interview-ready", max_length=240)
    mode: Literal["demo", "live"] = "demo"

    @field_validator("current_role", "target_role", "goal")
    @classmethod
    def normalize_text(cls, value: str) -> str:
        return " ".join(value.split())


class SkillGap(BaseModel):
    skill: str
    current: int = Field(ge=0, le=100)
    target: int = Field(ge=0, le=100)
    priority: Literal["Critical", "High", "Medium"]
    why: str


class SprintTask(BaseModel):
    week: int
    title: str
    outcome: str
    hours: int
    status: Literal["Start here", "Queued", "Stretch"] = "Queued"


class Evidence(BaseModel):
    label: str
    value: str
    source: str


class AgentTrace(BaseModel):
    agent: str
    action: str
    tool: str
    duration_ms: int


class CareerReport(BaseModel):
    request_id: str
    candidate_name: str
    target_role: str
    readiness_score: int
    readiness_delta: int
    headline: str
    summary: str
    strengths: list[str]
    gaps: list[SkillGap]
    sprint: list[SprintTask]
    portfolio_project: dict[str, str | list[str]]
    interview_questions: list[str]
    market_evidence: list[Evidence]
    agent_trace: list[AgentTrace]
    safety_notes: list[str]
    mode: Literal["demo", "live"]

