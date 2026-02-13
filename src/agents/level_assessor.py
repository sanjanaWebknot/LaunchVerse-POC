"""
Level Assessor Agent
Assigns skill levels (L1-L4) and extracts evidence for sub-skills
"""
from typing import Dict, List, Tuple
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate

from src.models.schemas import SkillLevel
from src.utils.logger import setup_logger, log_llm_call
from src.utils.config import Config


class LevelAssessorAgent:
    """
    Assigns level (L1-L4) and extracts evidence for a sub-skill
    """
    
    def __init__(self, llm=None):
        """
        Initialize the level assessor agent
        
        Args:
            llm: Language model instance (optional)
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
    
    def assess_sub_skill(
        self, 
        submission_text: str,
        rubric_name: str,
        sub_skill_name: str,
        level_descriptors: Dict[str, str]
    ) -> Tuple[SkillLevel, List[str], str]:
        """
        Assigns level (L1-L4) and extracts evidence for a sub-skill.
        
        Args:
            submission_text: The submission to assess
            rubric_name: Name of the rubric
            sub_skill_name: Name of the sub-skill
            level_descriptors: Dict mapping level (L1-L4) to descriptor text
            
        Returns:
            Tuple of (assigned_level, evidence_citations, rationale)
        """
        self.logger.info(f"Assessing {rubric_name} - {sub_skill_name}")
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert educational assessor using the AAC&U VALUE rubrics.

Assess this submission for {rubric_name} - {sub_skill_name}.

Level Descriptors:
L1: {l1}
L2: {l2}
L3: {l3}
L4: {l4}

Instructions:
1. Read the submission carefully
2. Compare the work against each level descriptor
3. Assign the most appropriate level (L1, L2, L3, or L4)
4. Extract 2-4 specific quotes from the submission as evidence
5. Provide a brief rationale (2-3 sentences) explaining your level assignment

Return your response as JSON with:
- "level": the assigned level (L1, L2, L3, or L4)
- "evidence": array of quoted text from the submission
- "rationale": explanation of the level assignment"""),
            ("user", "Submission:\n{submission}")
        ])
        
        formatted_prompt = prompt.format_messages(
            rubric_name=rubric_name,
            sub_skill_name=sub_skill_name,
            l1=level_descriptors.get("L1", ""),
            l2=level_descriptors.get("L2", ""),
            l3=level_descriptors.get("L3", ""),
            l4=level_descriptors.get("L4", ""),
            submission=submission_text[:2000]
        )
        
        response = self.llm.invoke(formatted_prompt)
        
        log_llm_call(
            self.logger,
            "LevelAssessor",
            str(formatted_prompt),
            response.content
        )
        
        # TODO: Implement proper JSON parsing
        # For now, return placeholder
        level = SkillLevel.L3
        evidence = ["Placeholder evidence 1", "Placeholder evidence 2"]
        rationale = "Placeholder rationale - implement JSON parsing"
        
        self.logger.info(f"Assigned level: {level}")
        return level, evidence, rationale
