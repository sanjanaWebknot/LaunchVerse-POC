"""
Percentile Conversion Engine
Converts (level + latent_score) to percentile ranking
"""
from src.models.schemas import SkillLevel


class PercentileEngine:
    """
    Converts skill level and latent score to percentile
    
    Uses static cohort distribution for POC:
    - L4: 85-100 (top 15%)
    - L3: 45-85 (next 40%)
    - L2: 15-45 (next 30%)
    - L1: 0-15 (bottom 15%)
    """
    
    # Static cohort distribution for POC
    COHORT_DISTRIBUTION = {
        "L4": {"floor": 85, "ceiling": 100, "range": 15},
        "L3": {"floor": 45, "ceiling": 85, "range": 40},
        "L2": {"floor": 15, "ceiling": 45, "range": 30},
        "L1": {"floor": 0, "ceiling": 15, "range": 15}
    }
    
    def convert_to_percentile(self, level: SkillLevel, latent_score: float) -> float:
        """
        Converts (level + latent_score) to percentile.
        
        Formula: Percentile = Level_Floor + (Latent_Score × Level_Range)
        
        Example:
        - Level L3, latent 0.7
        - L3 spans 45-85 (range=40)
        - Percentile = 45 + (0.7 × 40) = 45 + 28 = 73
        
        Args:
            level: Skill level (L1-L4)
            latent_score: Latent score (0.0-1.0)
            
        Returns:
            Percentile score (0.0-100.0)
        """
        if not 0.0 <= latent_score <= 1.0:
            raise ValueError(f"Latent score must be between 0.0 and 1.0, got {latent_score}")
        
        dist = self.COHORT_DISTRIBUTION[level.value]
        percentile = dist["floor"] + (latent_score * dist["range"])
        
        return round(percentile, 2)
