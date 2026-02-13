"""
Score Aggregation Engine
Aggregates sub-skill scores to surface skills and composite scores
"""
from typing import List
from src.models.schemas import SubSkillAssessment, SurfaceSkillAssessment


class AggregationEngine:
    """
    Aggregates scores at different levels:
    1. Sub-skills → Surface skills (simple average)
    2. Surface skills → Composite score (weighted sum)
    """
    
    # POC weights for composite score
    SKILL_WEIGHTS = {
        "Critical Thinking": 0.40,
        "Problem Solving": 0.35,
        "Creative Thinking": 0.25,
        "Inquiry and Analysis": 0.20,
        "Written Communication": 0.20,
        "Quantitative Literacy": 0.15,
        "Information Literacy": 0.15,
        "Integrative Learning": 0.10
    }
    
    def aggregate_sub_skills_to_surface(
        self, 
        sub_skill_assessments: List[SubSkillAssessment]
    ) -> float:
        """
        Averages sub-skill percentiles to get surface skill percentile.
        
        Example:
        Sub-skills: [77, 72, 80, 75, 78]
        Surface: (77+72+80+75+78)/5 = 76.4
        
        Args:
            sub_skill_assessments: List of sub-skill assessments
            
        Returns:
            Surface skill percentile (0.0-100.0)
        """
        if not sub_skill_assessments:
            raise ValueError("Cannot aggregate empty list of sub-skills")
        
        percentiles = [s.percentile for s in sub_skill_assessments]
        average = sum(percentiles) / len(percentiles)
        
        return round(average, 2)
    
    def calculate_composite_score(
        self, 
        surface_skills: List[SurfaceSkillAssessment]
    ) -> float:
        """
        Weighted sum of surface skill percentiles.
        
        Example:
        - Critical Thinking: 76 × 0.40 = 30.4
        - Problem Solving: 82 × 0.35 = 28.7
        - Creative Thinking: 70 × 0.25 = 17.5
        - Composite: 30.4 + 28.7 + 17.5 = 76.6
        
        Args:
            surface_skills: List of surface skill assessments
            
        Returns:
            Composite score (0.0-100.0)
        """
        if not surface_skills:
            raise ValueError("Cannot calculate composite score from empty list")
        
        # Calculate total weight for normalization
        total_weight = sum(
            self.SKILL_WEIGHTS.get(skill.skill_name, 0.0) 
            for skill in surface_skills
        )
        
        if total_weight == 0:
            raise ValueError("No valid skill weights found")
        
        # Calculate weighted sum
        composite = 0.0
        for skill in surface_skills:
            weight = self.SKILL_WEIGHTS.get(skill.skill_name, 0.0)
            composite += skill.percentile * weight
        
        # Normalize if weights don't sum to 1.0
        if total_weight != 1.0:
            composite = composite / total_weight
        
        return round(composite, 2)
