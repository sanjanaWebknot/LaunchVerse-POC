"""
Evaluation Workflow
Orchestrates the complete evaluation pipeline (Parallelized)
"""
from datetime import datetime
from typing import Dict, Any, List
import concurrent.futures

from src.models.schemas import (
    Submission, 
    EvaluationResult,
    SubSkillAssessment,
    SurfaceSkillAssessment,
    LatentIndicators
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
    Orchestrates the evaluation workflow with parallel execution:
    1. Rubric Selection
    2. Parallel Level Assessment (Batched per rubric + Latent Scoring)
    3. Percentile Conversion
    4. Aggregation
    5. Feedback Generation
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
        
        # Step 2: Assess rubrics in PARALLEL
        surface_skills = []
        
        with concurrent.futures.ThreadPoolExecutor() as executor:
            # Create a map of future -> rubric_name for debugging
            future_to_rubric = {
                executor.submit(
                    self._assess_rubric, 
                    submission.submission_text, 
                    r.rubric_name,
                    r.weight
                ): r.rubric_name 
                for r in selected_rubrics
            }
            
            for future in concurrent.futures.as_completed(future_to_rubric):
                rubric_name = future_to_rubric[future]
                try:
                    surface_skill = future.result()
                    surface_skills.append(surface_skill)
                except Exception as exc:
                    self.logger.error(f"Rubric assessment generated an exception for {rubric_name}: {exc}")
        
        # Step 3: Calculate composite score
        # Pass weights implicitly via surface_skills objects
        composite_score = self.aggregation_engine.calculate_composite_score(surface_skills)
        self.logger.info(f"Composite score: {composite_score}")
        
        # Step 4: Generate feedback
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
        rubric_name: str,
        rubric_weight: float = 0.0
    ) -> SurfaceSkillAssessment:
        """
        Assess a single rubric (all sub-skills) in one batch
        
        Args:
            submission_text: The submission text
            rubric_name: Name of the rubric to assess
            rubric_weight: Weight assigned by rubric selector
            
        Returns:
            SurfaceSkillAssessment with all sub-skills evaluated and weight set
        """
        self.logger.info(f"Assessing rubric: {rubric_name} (Weight: {rubric_weight})")
        
        # Get rubric definition
        rubric_key = rubric_name.lower().replace(" ", "_").replace("&", "and")
        rubric = get_rubric(rubric_key)
        
        if not rubric:
            raise ValueError(f"Rubric not found: {rubric_name}")
        
        # Step 2: Assess Levels & Extract Evidence (Parallel per rubric)
        # Now includes Structured Diagnostic Questioning
        rubric_result = self.level_assessor.assess_rubric(
            submission_text,
            rubric_name,
            rubric
        )

        # Step 3: Score Latent Indicators (Batched per rubric)
        # This evaluates within-level gradient
        latent_result = self.latent_scorer.score_rubric(
            submission_text,
            rubric_name,
            rubric_result.sub_skills
        )

        # Merge results
        # Create lookup for latent scores & rationales
        latent_map = {}
        latent_rationale_map = {}
        for score_item in latent_result.scores:
            key = score_item.sub_skill_name.strip().lower()
            latent_map[key] = score_item.latent_indicators
            latent_rationale_map[key] = score_item.rationale
            
            latent_map[score_item.sub_skill_name] = score_item.latent_indicators
            latent_rationale_map[score_item.sub_skill_name] = score_item.rationale

        # Process results
        sub_skill_assessments = []

        # Create lookup map from level results for easier access
        assessment_map = {}
        for res in rubric_result.sub_skills:
            # Store using normalized key for robust matching
            key = res.sub_skill_name.strip().lower()
            assessment_map[key] = res
            # Also store exact match just in case
            assessment_map[res.sub_skill_name] = res

        # Iterate through the rubric definition to ensure we process valid sub-skills
        for sub_skill_name, details in rubric["sub_skills"].items():

            # Find the result for this sub-skill
            normalized_name = sub_skill_name.strip().lower()
            result_data = assessment_map.get(normalized_name)

            if not result_data:
                self.logger.warning(f"Missing assessment for sub-skill {sub_skill_name} in {rubric_name}")
                continue

            # Get Latent Indicators & Rationale
            latent_indicators = latent_map.get(normalized_name)
            latent_rationale = latent_rationale_map.get(normalized_name, "Differentiated assessment performed.")
            
            if not latent_indicators:
                self.logger.warning(f"Missing latent score for sub-skill {sub_skill_name}")
                from src.models.schemas import LatentIndicators as DefaultLatentIndicators
                latent_indicators = DefaultLatentIndicators(
                    completeness=0.5, precision=0.5, coherence=0.5,
                    justification=0.5, intentionality=0.5
                )

            # Calculate latent score from indicators (average)
            latent_score = (
                latent_indicators.completeness +
                latent_indicators.precision +
                latent_indicators.coherence +
                latent_indicators.justification +
                latent_indicators.intentionality
            ) / 5.0

            # Step 4: Convert to percentile
            percentile = self.percentile_engine.convert_to_percentile(
                result_data.level,
                latent_score
            )

            # Create sub-skill assessment
            sub_skill_assessment = SubSkillAssessment(
                sub_skill_name=sub_skill_name,
                level=result_data.level,
                latent_score=latent_score,
                latent_indicators=latent_indicators,
                latent_rationale=latent_rationale,
                percentile=percentile,
                evidence_citations=result_data.evidence_citations,
                rationale=result_data.rationale,
                diagnostic_questions=result_data.diagnostic_questions,
                diagnostic_answers=result_data.diagnostic_answers
            )

            sub_skill_assessments.append(sub_skill_assessment)

        # Step 5: Aggregate sub-skills to surface skill
        surface_percentile = self.aggregation_engine.aggregate_sub_skills_to_surface(
            sub_skill_assessments
        )

        return SurfaceSkillAssessment(
            skill_name=rubric_name,
            sub_skills=sub_skill_assessments,
            percentile=surface_percentile,
            weight=rubric_weight
        )
