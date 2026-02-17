from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from enum import Enum


class SkillLevel(str, Enum):
    L1 = "L1"
    L2 = "L2"
    L3 = "L3"
    L4 = "L4"


class LatentIndicators(BaseModel):
    completeness: float = Field(ge=0.0, le=1.0, description="How fully does the work meet everything that the level expects?")
    precision: float = Field(ge=0.0, le=1.0, description="How clean, correct, and faithful is the execution?")
    coherence: float = Field(ge=0.0, le=1.0, description="Is the output internally consistent, or fragmented?")
    justification: float = Field(ge=0.0, le=1.0, description="How well does the work stay aligned to the stated issue, task, or context?")
    intentionality: float = Field(ge=0.0, le=1.0, description="Does the work look accidental or deliberate?")


class SubSkillAssessment(BaseModel):
    sub_skill_name: str
    level: SkillLevel
    latent_score: float = Field(ge=0.0, le=1.0)
    latent_indicators: LatentIndicators
    percentile: float = Field(ge=0.0, le=100.0)
    evidence_citations: List[str]
    rationale: str
    latent_rationale: str = Field(default="", description="Reasoning for the differentiated latent scores")
    diagnostic_questions: List[str] = Field(default_factory=list)
    diagnostic_answers: List[str] = Field(default_factory=list)


class SubSkillResult(BaseModel):
    """
    Optimized structure for single LLM call per sub-skill
    Includes diagnostic justification but NO latent scoring
    """
    sub_skill_name: str
    level: SkillLevel
    evidence_citations: List[str]
    rationale: str
    diagnostic_questions: List[str] = Field(default_factory=list)
    diagnostic_answers: List[str] = Field(default_factory=list)


class LatentScoreItem(BaseModel):
    sub_skill_name: str
    latent_indicators: LatentIndicators
    rationale: str = Field(description="Internal reasoning for these specific scores")

class LatentScoreBatch(BaseModel):
    rubric_name: str
    scores: List[LatentScoreItem]

class SubSkillLatentResult(BaseModel):
    """
    Merged structure for single LLM call per sub-skill
    Includes BOTH diagnostic assessment AND latent indicators
    """
    sub_skill_name: str
    level: SkillLevel
    evidence_citations: List[str]
    rationale: str
    latent_indicators: LatentIndicators
    latent_rationale: str
    diagnostic_questions: List[str] = Field(default_factory=list)
    diagnostic_answers: List[str] = Field(default_factory=list)


class RubricAssessmentOutput(BaseModel):
    """
    Structure for batched rubric assessment
    Returns list of sub-skill results
    NO latent scores
    """
    rubric_name: str
    sub_skills: List[SubSkillResult]


class RubricLatentAssessmentOutput(BaseModel):
    """
    Structure for rubric assessment that includes latent indicators
    """
    rubric_name: str
    sub_skills: List[SubSkillLatentResult]


class SurfaceSkillAssessment(BaseModel):
    skill_name: str
    sub_skills: List[SubSkillAssessment]
    percentile: float = Field(ge=0.0, le=100.0)
    weight: float = Field(ge=0.0, le=1.0, default=0.0)


class RubricSelection(BaseModel):
    rubric_name: str
    justification: Optional[str] = Field(default=None, description="Justification for selecting this rubric")
    weight: float = Field(ge=0.0, le=1.0, description="Weight of this rubric in the overall score. Sum of all weights must be 1.0.")


class RubricSelectionOutput(BaseModel):
    """Output schema for rubric selection agent"""
    selections: List[RubricSelection]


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
    predefined_rubrics: Optional[List[RubricSelection]] = Field(default=None, description="Optional override for rubric selection")


class EvaluationResult(BaseModel):
    submission_id: str
    team_id: str
    selected_rubrics: List[RubricSelection]
    surface_skills: List[SurfaceSkillAssessment]
    composite_score: float = Field(ge=0.0, le=100.0)
    feedback: str
    timestamp: str
