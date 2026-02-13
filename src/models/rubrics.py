"""
AAC&U VALUE Rubric Definitions
Loaded dynamically from JSON files in data/rubrics/
"""
import json
import os
import glob
from typing import Dict, Any
from src.utils.config import Config


# Cache for rubrics
RUBRIC_LIBRARY: Dict[str, Any] = {}


def load_rubrics():
    """Load all rubrics from JSON files into the library"""
    global RUBRIC_LIBRARY
    RUBRIC_LIBRARY.clear()
    
    # Ensure directory exists
    if not os.path.exists(Config.RUBRICS_DIR):
        print(f"Warning: Rubrics directory not found at {Config.RUBRICS_DIR}")
        return
    
    # Find all JSON files
    json_files = glob.glob(os.path.join(Config.RUBRICS_DIR, "*.json"))
    
    for file_path in json_files:
        try:
            with open(file_path, 'r') as f:
                rubric_data = json.load(f)
                
            # Use the file stem (filename without extension) as the key
            key = os.path.splitext(os.path.basename(file_path))[0]
            
            RUBRIC_LIBRARY[key] = rubric_data
            
        except Exception as e:
            print(f"Error loading rubric from {file_path}: {e}")


# Load on import
load_rubrics()


def get_rubric(rubric_key: str) -> dict:
    """Get a specific rubric by key"""
    if not RUBRIC_LIBRARY:
        load_rubrics()
    return RUBRIC_LIBRARY.get(rubric_key)


def get_all_rubrics() -> dict:
    """Get all rubrics"""
    if not RUBRIC_LIBRARY:
        load_rubrics()
    return RUBRIC_LIBRARY


def get_rubric_names() -> list:
    """Get list of all rubric names"""
    if not RUBRIC_LIBRARY:
        load_rubrics()
    return [rubric["name"] for rubric in RUBRIC_LIBRARY.values()]
