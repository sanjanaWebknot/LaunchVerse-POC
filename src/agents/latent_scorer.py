"""
Latent Scorer Agent
Calculates latent scores (0.0-1.0) for sub-skills based on assigned levels
"""
from typing import Dict, List, Any
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate

from src.models.schemas import SubSkillResult, LatentScoreBatch, LatentScoreItem
from src.utils.logger import setup_logger, log_llm_call
from src.utils.config import Config


class LatentScorerAgent:
    """
    Evaluates within-level gradient strength after level assignment.
    Does NOT change the level or re-evaluate descriptors.
    """
    
    def __init__(self, llm=None):
        self.logger = setup_logger("LatentScorer")
        
        if llm is None:
            if Config.ANTHROPIC_API_KEY:
                self.llm = ChatAnthropic(
                    model="claude-3-5-sonnet-20241022",
                    temperature=Config.TEMPERATURE,
                    api_key=Config.ANTHROPIC_API_KEY
                )
            else:
                self.llm = ChatOpenAI(
                    model=Config.MODEL_NAME,
                    temperature=Config.TEMPERATURE,
                    api_key=Config.OPENAI_API_KEY
                )
        else:
            self.llm = llm
            
    async def score_rubric(
        self, 
        submission_text: str,
        rubric_name: str,
        assessment_results: List[SubSkillResult]
    ) -> LatentScoreBatch:
        """
        Batched scoring of latent indicators for all sub-skills in a rubric.
        """
        self.logger.info(f"Scoring latent indicators for rubric: {rubric_name} (Batched)")
        
        # Build context from assessment results
        assessment_context = ""
        for res in assessment_results:
            assessment_context += f"\n### Sub-Skill: {res.sub_skill_name}\n"
            assessment_context += f"Assigned Level: {res.level.value}\n"
            assessment_context += f"Evidence: {res.evidence_citations}\n"
            assessment_context += f"Rationale: {res.rationale}\n"

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert evaluator measuring execution quality within an assigned level.

Input Context:
Rubric: {rubric_name}
Assigned Levels & Evidence:
{assessment_context}

Task:
For each sub-skill, evaluate the within-level strength (Latent Score) based on 5 universal indicators.
Do NOT change the assigned level.
Do NOT re-evaluate against the rubric descriptors.
Measure ONLY the quality of execution within that specific level band.

CRITICAL: Evaluate each indicator independently. Avoid 'flat' or 'uniform' scoring (e.g., assigning 0.7 to everything) unless the evidence truly warrants it. Performance typically varies across these dimensions. Discern the nuances.

Indicators (0.0 - 1.0):
1. Completeness: How fully does the work meet everything that the level expects?
2. Precision/Accuracy: How clean, correct, and faithful is the execution?
3. Coherence: Is the output internally consistent, or fragmented?
4. Strength of Justification: How well does the work stay aligned to the stated issue, task, or context?
5. Intentionality: Does the work look accidental or deliberate?

Scoring Guidance:
0.0-0.2: Minimal (barely meets level threshold)
0.3-0.5: Emerging (meets core requirements but shaky)
0.6-0.8: Competent (solid execution of the level)
0.9-1.0: Advanced (exemplary execution of the level, bordering on next level)

Output Requirements:
Return a JSON list of objects (one per sub-skill).
Each object MUST contain:
- sub_skill_name (exact match)
- rationale (Brief explanation of the nuances justifying the differentiated scores)
- latent_indicators object with the 5 scores
"""),
            ("user", "Submission Focus:\n{submission}")
        ])
        
        structured_llm = self.llm.with_structured_output(LatentScoreBatch)
        chain = prompt | structured_llm
        
        try:
            result = await chain.ainvoke({
                "rubric_name": rubric_name,
                "assessment_context": assessment_context,
                "submission": submission_text[:5000]  # Limit context as we rely heavily on extracted evidence
            })
            
            log_llm_call(
                self.logger,
                "LatentScorer",
                f"Scoring {len(assessment_results)} sub-skills for {rubric_name}",
                f"Processed {len(result.scores)} scores"
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in latent scoring: {e}")
            raise e
