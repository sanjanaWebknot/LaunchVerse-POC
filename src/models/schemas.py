from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from enum import Enum


class SkillLevel(str, Enum):
    L1 = "L1"
    L2 = "L2"
    L3 = "L3"
    L4 = "L4"


class LatentIndicators(BaseModel):
    completeness: float = Field(ge=0.0, le=1.0)
    precision: float = Field(ge=0.0, le=1.0)
    coherence: float = Field(ge=0.0, le=1.0)
    justification: float = Field(ge=0.0, le=1.0)
    intentionality: float = Field(ge=0.0, le=1.0)


class SubSkillAssessment(BaseModel):
    sub_skill_name: str
    level: SkillLevel
    latent_score: float = Field(ge=0.0, le=1.0)
    latent_indicators: LatentIndicators
    percentile: float = Field(ge=0.0, le=100.0)
    evidence_citations: List[str]
    rationale: str


class SurfaceSkillAssessment(BaseModel):
    skill_name: str
    sub_skills: List[SubSkillAssessment]
    percentile: float = Field(ge=0.0, le=100.0)


class RubricSelection(BaseModel):
    rubric_name: str
    justification: str


class TeamMemberContribution(BaseModel):
    member_id: str
    member_name: str
    contribution_description: str


class Submission(BaseModel):
    submission_id: str
    team_id: str
    challenge_description: str
    submission_text: str
    team_members: List[TeamMemberContribution]


class EvaluationResult(BaseModel):
    submission_id: str
    team_id: str
    selected_rubrics: List[RubricSelection]
    surface_skills: List[SurfaceSkillAssessment]
    composite_score: float = Field(ge=0.0, le=100.0)
    feedback: str
    timestamp: str
