"""
Level Assessor Agent (Split)
Assigns skill levels (L1-L4) via Structured Diagnostic Questioning
Each sub-skill is assessed in parallel with a separate LLM call.
"""
import asyncio
from typing import Dict, List, Tuple, Any
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate

from src.models.schemas import SkillLevel, RubricAssessmentOutput, SubSkillResult
from src.utils.logger import setup_logger, log_llm_call
from src.utils.config import Config


class LevelAssessorSplitAgent:
    """
    Assigns level (L1-L4) and extracts evidence for each sub-skill in parallel.
    Uses structured diagnostic questioning for higher reliability.
    """
    
    def __init__(self, llm=None):
        """
        Initialize the level assessor agent
        """
        self.logger = setup_logger("LevelAssessorSplit")
        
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
    ) -> RubricAssessmentOutput:
        """
        Assigns level (L1-L4) via diagnostic questioning.
        Runs each sub-skill assessment in parallel.
        """
        self.logger.info(f"Assessing rubric: {rubric_name} (Split/Parallel Diagnostics)")
        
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
        
        return RubricAssessmentOutput(
            rubric_name=rubric_name,
            sub_skills=results
        )

    async def assess_single_sub_skill(
        self,
        submission_text: str,
        rubric_name: str,
        sub_skill_name: str,
        sub_skill_details: Dict[str, Any]
    ) -> SubSkillResult:
        """
        Assess a single sub-skill using a dedicated LLM call.
        """
        self.logger.info(f"Assessing sub-skill: {sub_skill_name} in {rubric_name}")
        
        # Format the rubric descriptors for this specific sub-skill
        sub_skill_context = f"### Sub-Skill: {sub_skill_name}\n"
        sub_skill_context += f"L1: {sub_skill_details.get('L1', '')}\n"
        sub_skill_context += f"L2: {sub_skill_details.get('L2', '')}\n"
        sub_skill_context += f"L3: {sub_skill_details.get('L3', '')}\n"
        sub_skill_context += f"L4: {sub_skill_details.get('L4', '')}\n"

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert educational assessor using AAC&U VALUE rubrics.
Assess this submission against the specific sub-skill: {sub_skill_name} from the rubric: {rubric_name}.

Sub-Skill Definition:
{sub_skill_context}

Perform structured diagnostic evaluation:

1. Formulate 3-4 Diagnostic Questions:
   - Create inclusive questions that cover all performance bands (L1-L4).
   - Questions should distinguish between adjacent levels (e.g., "Does it merely list X or analyze X?").

2. Answer Diagnostic Questions:
   - Answer each question using specific evidence from the submission.

3. Assign Level (L1-L4):
   - Map your answers to the specific level descriptor.
   - Assign the HIGHEST level fully demonstrated.
   - Conservative scoring is preferred over inflation.

4. Evidence & Rationale:
   - Extract 2-4 short verbatim quotes as evidence.
   - Provide a brief rationale explaining the mapping.

Output Requirements:
Return a JSON object with:
- sub_skill_name: exact match: {sub_skill_name}
- level: (L1, L2, L3, or L4)
- evidence_citations: (array of short quotes)
- rationale: (level mapping explanation)
- diagnostic_questions: (list of 3-4 diagnostic questions)
- diagnostic_answers: (list of answers to those questions)
"""),
            ("user", "Submission:\n{submission}")
        ])
        
        # Use structured output
        structured_llm = self.llm.with_structured_output(SubSkillResult)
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
                "LevelAssessorSplit",
                f"Assessing {sub_skill_name} in {rubric_name}",
                f"Assigned level: {result.level}"
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in split assessment for {sub_skill_name}: {e}")
            raise e
