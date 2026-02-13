"""
Feedback Generator Agent
Creates summative, evidence-cited feedback for students
"""
from typing import List
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate

from src.models.schemas import SurfaceSkillAssessment
from src.utils.logger import setup_logger, log_llm_call
from src.utils.config import Config


class FeedbackGeneratorAgent:
    """
    Creates summative, evidence-cited feedback
    """
    
    def __init__(self, llm=None):
        """
        Initialize the feedback generator agent
        
        Args:
            llm: Language model instance (optional)
        """
        self.logger = setup_logger("FeedbackGenerator")
        
        if llm is None:
            if Config.ANTHROPIC_API_KEY:
                self.llm = ChatAnthropic(
                    model="claude-3-5-sonnet-20241022",
                    temperature=0.3,  # Slightly higher for more natural feedback
                    api_key=Config.ANTHROPIC_API_KEY
                )
            else:
                self.llm = ChatOpenAI(
                    model=Config.MODEL_NAME,
                    temperature=0.3,
                    api_key=Config.OPENAI_API_KEY
                )
        else:
            self.llm = llm
    
    def generate_feedback(
        self,
        submission_text: str,
        surface_skills: List[SurfaceSkillAssessment],
        composite_score: float
    ) -> str:
        """
        Creates summative, evidence-cited feedback.
        
        Format:
        - 2-3 sentences per skill
        - Cite specific evidence
        - What's working + what to improve
        
        Args:
            submission_text: The submission text
            surface_skills: List of assessed surface skills
            composite_score: Overall composite score
            
        Returns:
            Formatted feedback text
        """
        self.logger.info("Generating feedback")
        
        # Format skills for the prompt
        skills_summary = self._format_skills(surface_skills)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert educational assessor providing constructive, portfolio-ready feedback.

Generate feedback for this submission based on the skills assessment.

Skills Assessed:
{skills_summary}

Composite Score: {composite_score}/100

Guidelines:
1. Write 2-3 sentences per skill
2. Reference specific evidence from the submission
3. Highlight strengths first
4. Suggest concrete, actionable improvements
5. Be encouraging and constructive
6. Use professional but accessible language
7. Focus on growth and learning

Format:
**[Skill Name]** (Percentile: XX)
[Feedback paragraph]

[Next skill...]

**Overall**
[Concluding paragraph about composite performance and next steps]"""),
            ("user", "Submission:\n{submission}")
        ])
        
        formatted_prompt = prompt.format_messages(
            skills_summary=skills_summary,
            composite_score=composite_score,
            submission=submission_text[:2000]
        )
        
        response = self.llm.invoke(formatted_prompt)
        
        log_llm_call(
            self.logger,
            "FeedbackGenerator",
            str(formatted_prompt),
            response.content
        )
        
        self.logger.info("Feedback generated successfully")
        return response.content
    
    def _format_skills(self, surface_skills: List[SurfaceSkillAssessment]) -> str:
        """
        Format skills for the prompt
        
        Args:
            surface_skills: List of surface skill assessments
            
        Returns:
            Formatted string describing the skills
        """
        lines = []
        for skill in surface_skills:
            lines.append(f"\n{skill.skill_name} (Percentile: {skill.percentile})")
            for sub_skill in skill.sub_skills:
                lines.append(
                    f"  - {sub_skill.sub_skill_name}: {sub_skill.level.value} "
                    f"(Percentile: {sub_skill.percentile})"
                )
                lines.append(f"    Evidence: {', '.join(sub_skill.evidence_citations[:2])}")
        
        return "\n".join(lines)
