"""
Level & Latent Assessor Agent (Split)
Assigns skill levels (L1-L4) AND calculates latent indicators in a single LLM call.
Each sub-skill is assessed in parallel.
"""
import asyncio
from typing import Dict, List, Any
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate

from src.models.schemas import (
    SkillLevel, 
    RubricLatentAssessmentOutput, 
    SubSkillLatentResult,
    LatentIndicators
)
from src.utils.logger import setup_logger, log_llm_call
from src.utils.config import Config


class LevelLatentAssessorAgent:
    """
    Assigns level (L1-L4) and extracts evidence AND scores latent indicators for each sub-skill in parallel.
    Everything is handled in a single LLM call per sub-skill.
    """
    
    def __init__(self, llm=None):
        """
        Initialize the level & latent assessor agent
        """
        self.logger = setup_logger("LevelLatentAssessor")
        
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
    
    async def assess_rubric(
        self, 
        submission_text: str,
        rubric_name: str,
        rubric_data: Dict[str, Any]
    ) -> RubricLatentAssessmentOutput:
        """
        Assigns level and latent indicators via single-call diagnostics.
        Runs each sub-skill assessment in parallel.
        """
        self.logger.info(f"Assessing rubric: {rubric_name} (Split Level+Latent Parallel)")
        
        sub_skills = rubric_data.get("sub_skills", {})
        
        tasks = [
            self.assess_single_sub_skill(
                submission_text,
                rubric_name,
                sub_skill_name,
                details
            )
            for sub_skill_name, details in sub_skills.items()
        ]
        
        results = await asyncio.gather(*tasks)
        
        return RubricLatentAssessmentOutput(
            rubric_name=rubric_name,
            sub_skills=results
        )

    async def assess_single_sub_skill(
        self,
        submission_text: str,
        rubric_name: str,
        sub_skill_name: str,
        sub_skill_details: Dict[str, Any]
    ) -> SubSkillLatentResult:
        """
        Assess a single sub-skill (Level + Latent) using a dedicated LLM call.
        """
        self.logger.info(f"Assessing sub-skill (Level+Latent): {sub_skill_name} in {rubric_name}")
        
        # Format the rubric descriptors for this specific sub-skill
        sub_skill_context = f"### Sub-Skill: {sub_skill_name}\n"
        sub_skill_context += f"L1: {sub_skill_details.get('L1', '')}\n"
        sub_skill_context += f"L2: {sub_skill_details.get('L2', '')}\n"
        sub_skill_context += f"L3: {sub_skill_details.get('L3', '')}\n"
        sub_skill_context += f"L4: {sub_skill_details.get('L4', '')}\n"

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert educational assessor using AAC&U VALUE rubrics.
Your task is to assess this submission against the specific sub-skill: {sub_skill_name} from the rubric: {rubric_name}.

Sub-Skill Definition:
{sub_skill_context}

Perform a dual-stage assessment in ONE pass:

STAGE 1: Assigned Level (L1-L4) via Diagnostic Questioning:
1. Formulate 3-4 Diagnostic Questions that cover all bands and distinguish between levels.
2. Answer based on specific evidence.
3. Assign the HIGHEST level fully demonstrated.
4. Extract 2-4 short verbatim quotes as evidence.
5. Provide a brief rationale for the mapping.

STAGE 2: Latent Indicators (0.0 - 1.0):
Evaluate the within-level strength based on 5 universal indicators:
1. Completeness: How fully does the work meet the level's expectations?
2. Precision/Accuracy: How clean and correct is the execution?
3. Coherence: Is the output internally consistent?
4. Strength of Justification: Alignment to issue/task/context.
5. Intentionality: Is the work deliberate?

Scoring Guidance:
0.0-0.2: Minimal; 0.3-0.5: Emerging; 0.6-0.8: Competent; 0.9-1.0: Advanced.
Differentiate these scores based on evidence.

Output Requirements:
Return a JSON object with:
- sub_skill_name: exact match: {sub_skill_name}
- level: (L1, L2, L3, or L4)
- evidence_citations: (array of short quotes)
- rationale: (level mapping explanation)
- diagnostic_questions: (list of 3-4 diagnostic questions)
- diagnostic_answers: (list of answers to those questions)
- latent_indicators: (object with 5 scores: completeness, precision, coherence, justification, intentionality)
- latent_rationale: (explanation for the differentiated latent scores)
"""),
            ("user", "Submission:\n{submission}")
        ])
        
        # Use structured output
        structured_llm = self.llm.with_structured_output(SubSkillLatentResult)
        chain = prompt | structured_llm
        
        try:
            # Invoke the chain
            result = await chain.ainvoke({
                "rubric_name": rubric_name,
                "sub_skill_name": sub_skill_name,
                "sub_skill_context": sub_skill_context,
                "submission": submission_text[:10000]
            })
            
            log_llm_call(
                self.logger,
                "LevelLatentAssessor",
                f"Assessing {sub_skill_name} in {rubric_name}",
                f"Assigned level: {result.level}, Latent Avg: {sum(vars(result.latent_indicators).values())/5:.2f}"
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in level+latent assessment for {sub_skill_name}: {e}")
            raise e
