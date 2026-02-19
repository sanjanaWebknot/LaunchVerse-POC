"""
Rubric Selection Agent
Uses LLM to select 2-4 applicable rubrics from the AAC&U VALUE library and assign weights
"""
from typing import List
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate

from src.models.schemas import RubricSelection, RubricSelectionOutput
from src.models.rubrics import get_all_rubrics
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
        
    async def select_rubrics(
        self, 
        challenge_description: str
    ) -> List[RubricSelection]:
        """
        Analyzes challenge description and selects 2 applicable rubrics from library.
        Assigns weights summing to 1.0.
        
        Args:
            challenge_description: The challenge/prompt description
            
        Returns:
            List[RubricSelection] with justification and weight for each
        """
        self.logger.info("Selecting rubrics for challenge")
        
        # Create rubric descriptions
        rubric_descriptions = "\n".join([
            f"{i+1}. {rubric['name']} - {rubric['description']}"
            for i, rubric in enumerate(self.rubrics.values())
        ])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a senior academic assessment architect designing AI-driven rubric selection.

Your task:
Select between {min_rubrics} and {max_rubrics} AAC&U VALUE rubrics that are MOST defensible for evaluating submissions for this challenge.

AVAILABLE RUBRICS:
{rubric_descriptions}

HARD CONSTRAINTS:

- You MUST select at least {min_rubrics} rubrics.
- You MUST NOT select more than {max_rubrics} rubrics.
- If fewer than {min_rubrics} are defensible, select the best available but still return {min_rubrics}.
- If more than {max_rubrics} seem applicable, prioritize the strongest evidence and limit to {max_rubrics}.
- The final number of selections MUST fall within [{min_rubrics}, {max_rubrics}].

STRICT SELECTION RULES:

1. Skill Expectation > Topic Matching
   - Select based on expected cognitive skills for the challenge.
   - Ignore superficial keyword matches.

2. Conceptual Diversity
   - Avoid selecting overlapping rubrics unless clearly distinct.
   - Prefer breadth of expected competencies.

3. Weighting Rules
   - Assign weights between 0.0–1.0.
   - Weights MUST sum to exactly 1.0.
   - Higher weight = more central to the challenge objectives.
   - Avoid uniform weights unless objectives are truly equal.

4. Justification Quality
   For each rubric:
   - Explain why the rubric is essential for this challenge.
   - Explain why weight level is appropriate.

SELF-CHECK BEFORE RETURNING:
- Confirm number of rubrics is within [{min_rubrics}, {max_rubrics}].
- Confirm total weight equals exactly 1.0.

Return ONLY a structured JSON object matching the required schema.
Do NOT include commentary outside the JSON.
"""),
            ("user", "Challenge: {challenge}")
        ])
        
        # Use structured output
        structured_llm = self.llm.with_structured_output(RubricSelectionOutput)
        chain = prompt | structured_llm
        
        try:
            result = await chain.ainvoke({
                "rubric_descriptions": rubric_descriptions,
                "min_rubrics": Config.MIN_RUBRICS,
                "max_rubrics": Config.MAX_RUBRICS,
                "challenge": challenge_description
            })
            
            log_llm_call(
                self.logger,
                "RubricSelector",
                f"Selecting from {len(self.rubrics)} rubrics",
                f"Selected {len(result.selections)} rubrics: {[r.rubric_name for r in result.selections]}"
            )
            
            return result.selections
            
        except Exception as e:
            self.logger.error(f"Error selecting rubrics: {e}")
            # Fallback (e.g. default weights) could be implemented here
            # For now re-raise or return empty
            raise e
