"""
Rubric Selection Agent
Uses LLM to select 2-4 applicable rubrics from the AAC&U VALUE library
"""
from typing import List
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import PydanticOutputParser

from src.models.schemas import RubricSelection
from src.models.rubrics import get_all_rubrics, get_rubric_names
from src.utils.logger import setup_logger, log_llm_call
from src.utils.config import Config


class RubricSelectorAgent:
    """
    Analyzes submission and selects 2-4 applicable rubrics from library
    """
    
    def __init__(self, llm=None):
        """
        Initialize the rubric selector agent
        
        Args:
            llm: Language model instance (optional, will use default if not provided)
        """
        self.logger = setup_logger("RubricSelector")
        
        if llm is None:
            # Use Anthropic by default for better reasoning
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
        
        self.rubrics = get_all_rubrics()
        self.rubric_names = get_rubric_names()
        
    def select_rubrics(
        self, 
        challenge_description: str, 
        submission_text: str
    ) -> List[RubricSelection]:
        """
        Analyzes submission and selects 2-4 applicable rubrics from library.
        
        Args:
            challenge_description: The challenge/prompt description
            submission_text: The student submission text
            
        Returns:
            List[RubricSelection] with justification for each
        """
        self.logger.info("Selecting rubrics for submission")
        
        # Create rubric descriptions
        rubric_descriptions = "\n".join([
            f"{i+1}. {rubric['name']} - {rubric['description']}"
            for i, rubric in enumerate(self.rubrics.values())
        ])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert educational assessor. Analyze the challenge and submission to select 2-4 applicable rubrics from the AAC&U VALUE library.

Available rubrics:
{rubric_descriptions}

Selection criteria:
- What skills are actually demonstrated in the submission
- What evidence is available for assessment
- Challenge requirements
- Quality and depth of work shown

You must select between {min_rubrics} and {max_rubrics} rubrics.

For each selected rubric, provide:
1. The exact rubric name from the list above
2. A clear justification explaining why this rubric is applicable and what evidence supports its use

Return your response as a JSON array of objects, each with "rubric_name" and "justification" fields."""),
            ("user", "Challenge: {challenge}\n\nSubmission: {submission}")
        ])
        
        # Format the prompt
        formatted_prompt = prompt.format_messages(
            rubric_descriptions=rubric_descriptions,
            min_rubrics=Config.MIN_RUBRICS,
            max_rubrics=Config.MAX_RUBRICS,
            challenge=challenge_description,
            submission=submission_text[:2000]  # Limit submission length
        )
        
        # Call LLM
        response = self.llm.invoke(formatted_prompt)
        
        # Log the call
        log_llm_call(
            self.logger,
            "RubricSelector",
            str(formatted_prompt),
            response.content
        )
        
        # Parse response (simplified for POC - in production, use structured output)
        # For now, return placeholder
        # TODO: Implement proper JSON parsing
        
        selections = [
            RubricSelection(
                rubric_name="Critical Thinking",
                justification="Placeholder - implement JSON parsing"
            )
        ]
        
        self.logger.info(f"Selected {len(selections)} rubrics")
        return selections
