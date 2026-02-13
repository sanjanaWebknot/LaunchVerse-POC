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
        Creates summative, evidence-cited feedback using strict structured input (Optimization #10)
        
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

Generate feedback strictly based on the provided skills assessment data. Do NOT re-analyze the submission for new insights; use ONLY the provided scores and evidence.

Skills Assessed:
{skills_summary}

Composite Score: {composite_score}/100

Guidelines:
1. For each Surface Skill, write a structured feedback block.
2. Ground your feedback in the provided Level, Diagnostic Questioning (Q&A), and Evidence.
3. Structure:
   **[Skill Name]** (Percentile: XX)
   
   Strength:
   - [One specific strength based on high-scoring sub-skills or positive evidence]
   
   Improvement:
   - [One specific area for improvement based on lower-scoring sub-skills/levels]
   
   Summary:
   - [2-3 sentences synthesizing performance, referencing both the diagnostic findings and specific evidence provided]

3. **Overall**
   - [Concluding paragraph about composite performance and next steps]

4. Tone: Encouraging, constructive, professional.
5. Focus on growth and learning. In your response avoid referring to "questions" and "answers" for the diagnostic parts. Use natural language feedback and mention the diagnostic results."""),
            ("user", "Submission Context (for reference only):\n{submission}")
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
                citation_summary = "; ".join(sub_skill.evidence_citations[:2])
                diagnostics = []
                for q, a in zip(sub_skill.diagnostic_questions, sub_skill.diagnostic_answers):
                    diagnostics.append(f"Q: {q}\nA: {a}")
                diagnostics_summary = "\n    ".join(diagnostics)
                
                lines.append(
                    f"  - {sub_skill.sub_skill_name}: {sub_skill.level.value} "
                    f"(Percentile: {sub_skill.percentile})\n"
                    f"    Latent Score: {sub_skill.latent_score:.2f}\n"
                    f"    Diagnostic Q&A:\n    {diagnostics_summary}\n"
                    f"    Evidence: {citation_summary}"
                )
        
        return "\n".join(lines)
