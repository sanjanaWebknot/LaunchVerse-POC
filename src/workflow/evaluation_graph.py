"""
Evaluation Workflow
Orchestrates the complete evaluation pipeline (Parallelized)
"""
from datetime import datetime
from typing import Dict, Any, List
import asyncio
import time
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
from src.agents.level_assessor_split import LevelAssessorSplitAgent
from src.agents.level_latent_assessor import LevelLatentAssessorAgent
from src.agents.latent_scorer import LatentScorerAgent
from src.agents.feedback_generator import FeedbackGeneratorAgent
from src.engines.percentile_engine import PercentileEngine
from src.engines.aggregation_engine import AggregationEngine
from src.utils.logger import setup_logger
from src.utils.config import Config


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
        
        # Select assessor based on Config
        if Config.ASSESSOR_MODE == "SPLIT":
            self.logger.info("Using LevelAssessorSplitAgent (Parallel sub-skills)")
            self.level_assessor = LevelAssessorSplitAgent()
        elif Config.ASSESSOR_MODE == "SPLIT_LATENT":
            self.logger.info("Using LevelLatentAssessorAgent (Merged Level+Latent, Parallel sub-skills)")
            self.level_assessor = LevelLatentAssessorAgent()
        else:
            self.logger.info("Using LevelAssessorAgent (Batched sub-skills)")
            self.level_assessor = LevelAssessorAgent()
            
        self.latent_scorer = LatentScorerAgent()
        self.feedback_generator = FeedbackGeneratorAgent()
        
        # Initialize engines
        self.percentile_engine = PercentileEngine()
        self.aggregation_engine = AggregationEngine()
    
    async def run(self, submission: Submission) -> EvaluationResult:
        """
        Execute evaluation workflow
        
        Args:
            submission: Submission to evaluate
            
        Returns:
            EvaluationResult with scores and feedback
        """
        start_total = time.perf_counter()
        self.logger.info(f"Starting evaluation for submission {submission.submission_id} (Mode: {Config.ASSESSOR_MODE})")
        
        # Step 1: Select rubrics
        start = time.perf_counter()
        
        if submission.predefined_rubrics:
            self.logger.info("Using predefined rubrics from submission")
            selected_rubrics = submission.predefined_rubrics
        else:
            self.logger.info("Automatically selecting rubrics based on challenge description")
            selected_rubrics = await self.rubric_selector.select_rubrics(
                submission.challenge_description
            )
            
        end = time.perf_counter()
        self.logger.info(f"[Timing] Rubric Selection: {end - start:.3f}s")
        self.logger.info(f"Selected {len(selected_rubrics)} rubrics in {end - start} seconds")
        
        # Step 2: Assess rubrics in PARALLEL using asyncio.gather
        start = time.perf_counter()
        
        tasks = [
            self._assess_rubric(
                submission.submission_text, 
                r.rubric_name,
                r.weight
            )
            for r in selected_rubrics
        ]
        
        surface_skills = await asyncio.gather(*tasks)
        
        end = time.perf_counter()
        self.logger.info(f"[Timing] Parallel Rubric Assessment: {end - start:.3f}s")
        
        # Step 3: Calculate composite score
        # Pass weights implicitly via surface_skills objects
        start = time.perf_counter()
        composite_score = self.aggregation_engine.calculate_composite_score(surface_skills)
        end = time.perf_counter()
        self.logger.info(f"[Timing] Composite Score Calculation: {end - start:.3f}s")
        self.logger.info(f"Composite score: {composite_score}")
        
        # Step 4: Generate feedback
        start = time.perf_counter()
        feedback = await self.feedback_generator.generate_feedback(
            surface_skills,
            composite_score
        )
        end = time.perf_counter()
        self.logger.info(f"[Timing] Feedback Generation: {end - start:.3f}s")
        
        total_time = time.perf_counter() - start_total
        self.logger.info(f"[Timing] TOTAL WORKFLOW: {total_time:.3f}s")

        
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
    
    async def _assess_rubric(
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
        start_total = time.perf_counter()
        self.logger.info(f"Assessing rubric: {rubric_name} (Weight: {rubric_weight})")
        
        # Get rubric definition
        rubric_key = rubric_name.lower().replace(" ", "_").replace("&", "and")
        rubric = get_rubric(rubric_key)
        
        if not rubric:
            raise ValueError(f"Rubric not found: {rubric_name}")
        
        # Step 2: Assess Levels & Extract Evidence (Parallel per rubric)
        start_step = time.perf_counter()
        rubric_result = await self.level_assessor.assess_rubric(
            submission_text,
            rubric_name,
            rubric
        )
        self.logger.info(
            f"[Timing][{rubric_name}] Level Assessment: {time.perf_counter() - start_step:.3f}s"
        )

        # Step 3: Score Latent Indicators
        latent_map = {}
        latent_rationale_map = {}
        
        if Config.ASSESSOR_MODE == "SPLIT_LATENT":
            # Latent scores already included in rubric_result
            self.logger.info(f"Skipping separate latent scoring for {rubric_name} (SPLIT_LATENT mode)")
            for res in rubric_result.sub_skills:
                key = res.sub_skill_name.strip().lower()
                latent_map[key] = res.latent_indicators
                latent_rationale_map[key] = res.latent_rationale
                # Also store exact match
                latent_map[res.sub_skill_name] = res.latent_indicators
                latent_rationale_map[res.sub_skill_name] = res.latent_rationale
        else:
            # Step 3: Score Latent Indicators (Batched per rubric)
            start_step = time.perf_counter()
            latent_result = await self.latent_scorer.score_rubric(
                submission_text,
                rubric_name,
                rubric_result.sub_skills
            )
            self.logger.info(
                f"[Timing][{rubric_name}] Latent Scoring: {time.perf_counter() - start_step:.3f}s"
            )

            # Create lookup for latent scores & rationales
            for score_item in latent_result.scores:
                key = score_item.sub_skill_name.strip().lower()
                latent_map[key] = score_item.latent_indicators
                latent_rationale_map[key] = score_item.rationale
                # Also store exact match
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
        total_rubric_time = time.perf_counter() - start_total
        self.logger.info(
            f"[Timing][{rubric_name}] TOTAL: {total_rubric_time:.3f}s"
        )
        return SurfaceSkillAssessment(
            skill_name=rubric_name,
            sub_skills=sub_skill_assessments,
            percentile=surface_percentile,
            weight=rubric_weight
        )
        

