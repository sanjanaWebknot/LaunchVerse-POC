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
    2. Surface skills → Composite score (weighted sum based on LLM assignment)
    """
    
    def aggregate_sub_skills_to_surface(
        self, 
        sub_skill_assessments: List[SubSkillAssessment]
    ) -> float:
        """
        Averages sub-skill percentiles to get surface skill percentile.
        
        Result is rounded to 2 decimal places.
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
        Uses dynamic weights assigned to each surface skill.
        
        Example:
        - Critical Thinking: 76 (weight 0.6)
        - Problem Solving: 82 (weight 0.4)
        - Composite: (76*0.6) + (82*0.4) = 78.4
        
        Args:
            surface_skills: List of assessed surface skills with weights
            
        Returns:
            Composite score (0.0-100.0)
        """
        if not surface_skills:
            raise ValueError("Cannot calculate composite score from empty list")
        
        # Compute total weight
        total_weight = sum(skill.weight for skill in surface_skills)
        
        # Logic for fallback if weights not present (e.g. strict 0.0)
        # However, RubricSelector should assign them.
        # If total_weight is 0, default to equal weights
        if total_weight <= 0.0:
            weight_per_skill = 1.0 / len(surface_skills)
            composite = sum(skill.percentile * weight_per_skill for skill in surface_skills)
            return round(composite, 2)
            
        # Calculate weighted sum
        composite = 0.0
        for skill in surface_skills:
            composite += skill.percentile * skill.weight
        
        # Normalize if needed (e.g. if LLM returned 0.99 total)
        if abs(total_weight - 1.0) > 0.001:
             composite = composite / total_weight
        
        return round(composite, 2)
