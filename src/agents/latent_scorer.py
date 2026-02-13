"""
Latent Score Calculator Agent
Calculates latent scores (0.0-1.0) using 5 quality indicators
"""
from typing import List
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate

from src.models.schemas import SkillLevel, LatentIndicators
from src.utils.logger import setup_logger, log_llm_call
from src.utils.config import Config


class LatentScorerAgent:
    """
    Calculates latent score (0.0-1.0) using 5 indicators:
    1. Completeness
    2. Precision
    3. Coherence
    4. Justification
    5. Intentionality
    """
    
    def __init__(self, llm=None):
        """
        Initialize the latent scorer agent
        
        Args:
            llm: Language model instance (optional)
        """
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
    
    def calculate_latent_score(
        self,
        submission_text: str,
        sub_skill_name: str,
        assigned_level: SkillLevel,
        level_descriptor: str,
        evidence: List[str]
    ) -> LatentIndicators:
        """
        Calculates latent score (0.0-1.0) using 5 indicators.
        
        Args:
            submission_text: The submission text
            sub_skill_name: Name of the sub-skill
            assigned_level: The assigned level (L1-L4)
            level_descriptor: Description of what the level expects
            evidence: List of evidence citations
            
        Returns:
            LatentIndicators with scores for each dimension
        """
        self.logger.info(f"Calculating latent score for {sub_skill_name} at {assigned_level}")
        
        evidence_text = "\n".join([f"- {e}" for e in evidence])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert educational assessor evaluating the quality within an assigned level.

Evaluate the quality within {assigned_level} for {sub_skill_name}.

Level Expectation: {level_descriptor}

Evidence from submission:
{evidence}

Rate each indicator on a scale of 0.0 to 1.0:

1. COMPLETENESS (0.0-1.0): How fully does the work meet everything the level expects?
   - 0.0-0.3: Major gaps, many expected elements missing
   - 0.4-0.6: Some elements present, but incomplete
   - 0.7-0.9: Most elements present and well-developed
   - 1.0: All elements fully present and comprehensive

2. PRECISION (0.0-1.0): How clean, correct, and faithful is the execution?
   - 0.0-0.3: Many errors, imprecise language, unclear execution
   - 0.4-0.6: Some errors, generally correct but could be sharper
   - 0.7-0.9: Very few errors, precise and accurate
   - 1.0: Flawless execution, highly precise

3. COHERENCE (0.0-1.0): Is the output internally consistent or fragmented?
   - 0.0-0.3: Fragmented, contradictory, disconnected
   - 0.4-0.6: Mostly coherent with some inconsistencies
   - 0.7-0.9: Well-integrated and consistent
   - 1.0: Perfectly coherent and unified

4. JUSTIFICATION (0.0-1.0): How well aligned to the stated issue/task/context?
   - 0.0-0.3: Poorly aligned, misses the point
   - 0.4-0.6: Somewhat aligned, addresses task partially
   - 0.7-0.9: Well-aligned, directly addresses task
   - 1.0: Perfectly aligned and responsive

5. INTENTIONALITY (0.0-1.0): Does the work look accidental or deliberate?
   - 0.0-0.3: Appears rushed, accidental, or careless
   - 0.4-0.6: Shows some deliberation but inconsistent
   - 0.7-0.9: Clearly deliberate and thoughtful
   - 1.0: Highly intentional and purposeful

Return JSON with scores for each indicator:
{{
  "completeness": 0.0-1.0,
  "precision": 0.0-1.0,
  "coherence": 0.0-1.0,
  "justification": 0.0-1.0,
  "intentionality": 0.0-1.0
}}"""),
            ("user", "Submission excerpt:\n{submission}")
        ])
        
        formatted_prompt = prompt.format_messages(
            assigned_level=assigned_level.value,
            sub_skill_name=sub_skill_name,
            level_descriptor=level_descriptor,
            evidence=evidence_text,
            submission=submission_text[:1500]
        )
        
        response = self.llm.invoke(formatted_prompt)
        
        log_llm_call(
            self.logger,
            "LatentScorer",
            str(formatted_prompt),
            response.content
        )
        
        # TODO: Implement proper JSON parsing
        # For now, return placeholder
        indicators = LatentIndicators(
            completeness=0.75,
            precision=0.70,
            coherence=0.80,
            justification=0.75,
            intentionality=0.78
        )
        
        avg_score = (
            indicators.completeness +
            indicators.precision +
            indicators.coherence +
            indicators.justification +
            indicators.intentionality
        ) / 5.0
        
        self.logger.info(f"Latent score: {avg_score:.2f}")
        return indicators
