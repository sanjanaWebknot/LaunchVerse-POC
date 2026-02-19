"""
Configuration management for LaunchVerse Evaluation Pipeline
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Application configuration"""
    
    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    
    # Model Configuration
    MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4.1-mini")
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))
    
    # Paths
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    DATA_DIR = os.path.join(BASE_DIR, "data")
    RUBRICS_DIR = os.path.join(DATA_DIR, "rubrics")
    SUBMISSIONS_DIR = os.path.join(DATA_DIR, "submissions")
    OUTPUTS_DIR = os.path.join(DATA_DIR, "outputs")
    
    # Evaluation Settings
    MIN_RUBRICS = 2
    MAX_RUBRICS = 2
    # Modes: "BATCHED", "SPLIT", "SPLIT_LATENT"
    ASSESSOR_MODE = "SPLIT_LATENT"
    
    @classmethod
    def validate(cls):
        """Validate configuration"""
        if not cls.OPENAI_API_KEY and not cls.ANTHROPIC_API_KEY:
            raise ValueError("At least one API key (OpenAI or Anthropic) must be set")
        
        # Create directories if they don't exist
        for directory in [cls.DATA_DIR, cls.RUBRICS_DIR, cls.SUBMISSIONS_DIR, cls.OUTPUTS_DIR]:
            os.makedirs(directory, exist_ok=True)
        
        return True


# Validate configuration on import
Config.validate()
