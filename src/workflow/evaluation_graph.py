"""
Evaluation Workflow using LangGraph
Orchestrates the complete evaluation pipeline
"""
from datetime import datetime
from typing import Dict, Any

from src.models.schemas import (
    Submission, 
    EvaluationResult,
    SubSkillAssessment,
    SurfaceSkillAssessment
)
from src.models.rubrics import get_rubric
from src.agents.rubric_selector import RubricSelectorAgent
from src.agents.level_assessor import LevelAssessorAgent
from src.agents.latent_scorer import LatentScorerAgent
from src.agents.feedback_generator import FeedbackGeneratorAgent
from src.engines.percentile_engine import PercentileEngine
from src.engines.aggregation_engine import AggregationEngine
from src.utils.logger import setup_logger


class EvaluationWorkflow:
    """
    Orchestrates the evaluation workflow:
    1. Rubric Selection
    2. Level Assessment (for each rubric)
    3. Latent Scoring (for each sub-skill)
    4. Percentile Conversion
    5. Aggregation
    6. Feedback Generation
    """
    
    def __init__(self):
        """Initialize the workflow with all agents and engines"""
        self.logger = setup_logger("EvaluationWorkflow")
        
        # Initialize agents
        self.rubric_selector = RubricSelectorAgent()
        self.level_assessor = LevelAssessorAgent()
        self.latent_scorer = LatentScorerAgent()
        self.feedback_generator = FeedbackGeneratorAgent()
        
        # Initialize engines
        self.percentile_engine = PercentileEngine()
        self.aggregation_engine = AggregationEngine()
    
    def run(self, submission: Submission) -> EvaluationResult:
        """
        Execute evaluation workflow
        
        Args:
            submission: Submission to evaluate
            
        Returns:
            EvaluationResult with scores and feedback
        """
        self.logger.info(f"Starting evaluation for submission {submission.submission_id}")
        
        # Step 1: Select rubrics
        selected_rubrics = self.rubric_selector.select_rubrics(
            submission.challenge_description,
            submission.submission_text
        )
        self.logger.info(f"Selected {len(selected_rubrics)} rubrics")
        
        # Step 2-5: Assess each rubric
        surface_skills = []
        
        for rubric_selection in selected_rubrics:
            surface_skill = self._assess_rubric(
                submission.submission_text,
                rubric_selection.rubric_name
            )
            surface_skills.append(surface_skill)
        
        # Step 6: Calculate composite score
        composite_score = self.aggregation_engine.calculate_composite_score(surface_skills)
        self.logger.info(f"Composite score: {composite_score}")
        
        # Step 7: Generate feedback
        feedback = self.feedback_generator.generate_feedback(
            submission.submission_text,
            surface_skills,
            composite_score
        )
        
        # Create result
        result = EvaluationResult(
            submission_id=submission.submission_id,
            team_id=submission.team_id,
            selected_rubrics=selected_rubrics,
            surface_skills=surface_skills,
            composite_score=composite_score,
            feedback=feedback,
            timestamp=datetime.now().isoformat()
        )
        
        self.logger.info("Evaluation complete")
        return result
    
    def _assess_rubric(
        self, 
        submission_text: str, 
        rubric_name: str
    ) -> SurfaceSkillAssessment:
        """
        Assess a single rubric (all sub-skills)
        
        Args:
            submission_text: The submission text
            rubric_name: Name of the rubric to assess
            
        Returns:
            SurfaceSkillAssessment with all sub-skills evaluated
        """
        self.logger.info(f"Assessing rubric: {rubric_name}")
        
        # Get rubric definition
        rubric_key = rubric_name.lower().replace(" ", "_").replace("&", "and")
        rubric = get_rubric(rubric_key)
        
        if not rubric:
            raise ValueError(f"Rubric not found: {rubric_name}")
        
        # Assess each sub-skill
        sub_skill_assessments = []
        
        for sub_skill_name, level_descriptors in rubric["sub_skills"].items():
            # Step 2: Assess level
            level, evidence, rationale = self.level_assessor.assess_sub_skill(
                submission_text,
                rubric_name,
                sub_skill_name,
                level_descriptors
            )
            
            # Step 3: Calculate latent score
            latent_indicators = self.latent_scorer.calculate_latent_score(
                submission_text,
                sub_skill_name,
                level,
                level_descriptors[level.value],
                evidence
            )
            
            # Calculate average latent score
            latent_score = (
                latent_indicators.completeness +
                latent_indicators.precision +
                latent_indicators.coherence +
                latent_indicators.justification +
                latent_indicators.intentionality
            ) / 5.0
            
            # Step 4: Convert to percentile
            percentile = self.percentile_engine.convert_to_percentile(level, latent_score)
            
            # Create sub-skill assessment
            sub_skill_assessment = SubSkillAssessment(
                sub_skill_name=sub_skill_name,
                level=level,
                latent_score=latent_score,
                latent_indicators=latent_indicators,
                percentile=percentile,
                evidence_citations=evidence,
                rationale=rationale
            )
            
            sub_skill_assessments.append(sub_skill_assessment)
        
        # Step 5: Aggregate sub-skills to surface skill
        surface_percentile = self.aggregation_engine.aggregate_sub_skills_to_surface(
            sub_skill_assessments
        )
        
        return SurfaceSkillAssessment(
            skill_name=rubric_name,
            sub_skills=sub_skill_assessments,
            percentile=surface_percentile
        )
