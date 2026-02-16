"""
Level Assessor Agent
Assigns skill levels (L1-L4) via Structured Diagnostic Questioning
"""
from typing import Dict, List, Tuple, Any
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate

from src.models.schemas import SkillLevel, RubricAssessmentOutput
from src.utils.logger import setup_logger, log_llm_call
from src.utils.config import Config


class LevelAssessorAgent:
    """
    Assigns level (L1-L4) and extracts evidence for all sub-skills in a rubric (Batched)
    Uses structured diagnostic questioning for higher reliability.
    """
    
    def __init__(self, llm=None):
        """
        Initialize the level assessor agent
        """
        self.logger = setup_logger("LevelAssessor")
        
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
        Does NOT calculate latent scores.
        """
        self.logger.info(f"Assessing rubric: {rubric_name} (Batched with Diagnostics)")
        
        # Format the rubric descriptors for the prompt
        rubric_context = ""
        for sub_skill, details in rubric_data.get("sub_skills", {}).items():
            rubric_context += f"\n### Sub-Skill: {sub_skill}\n"
            rubric_context += f"L1: {details.get('L1', '')}\n"
            rubric_context += f"L2: {details.get('L2', '')}\n"
            rubric_context += f"L3: {details.get('L3', '')}\n"
            rubric_context += f"L4: {details.get('L4', '')}\n"

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert educational assessor using AAC&U VALUE rubrics.
Assess this submission against the rubric: {rubric_name}.

Rubric Definition:
{rubric_context}

For EACH sub-skill listed above, perform structured diagnostic evaluation:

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
Return a JSON list of objects (one per sub-skill).
Each object MUST contain:
- sub_skill_name (exact match to rubric definition)
- diagnostic_questions (list of strings)
- diagnostic_answers (list of strings)
- level (L1, L2, L3, or L4)
- evidence_citations (array of quotes)
- rationale (mapping explanation)

You MUST assess ALL sub-skills listed.
Do NOT score latent indicators here. Focus ONLY on level assignment.
"""),
            ("user", "Submission:\n{submission}")
        ])
        
        # Use structured output
        structured_llm = self.llm.with_structured_output(RubricAssessmentOutput)
        chain = prompt | structured_llm
        
        try:
            # Invoke the chain
            result = await chain.ainvoke({
                "rubric_name": rubric_name,
                "rubric_context": rubric_context,
                "submission": submission_text[:10000]
            })
            
            log_llm_call(
                self.logger,
                "LevelAssessor",
                f"Assessing {rubric_name} with {len(rubric_data.get('sub_skills', {}))} sub-skills",
                f"Processed {len(result.sub_skills)} sub-skills"
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in batch assessment: {e}")
            raise e
