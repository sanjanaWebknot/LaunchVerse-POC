"""
Main entry point for LaunchVerse Evaluation Pipeline
Supports:
- CLI execution
- FastAPI route
"""
import json
import sys
import os
from pathlib import Path
import asyncio
from fastapi import FastAPI,HTTPException
# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from datetime import datetime

from src.models.schemas import Submission
from src.workflow.evaluation_graph import EvaluationWorkflow
from src.utils.config import Config
from src.utils.logger import setup_logger
logger = setup_logger("Main")

app = FastAPI(title="LaunchVerse Evaluation API", version="1.0.0")
@app.post("/evaluate")
async def evaluate_submission(submission:Submission):
    """Evaluate submission endpoint"""
    try:
        logger.info(f"API for submission recieved as {submission}")
        workflow = EvaluationWorkflow()
        result = await workflow.run(submission)
        return result
    except Exception as e:
        logger.error(f"Error during evaluation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def main():
    """Main execution function"""
    
    try:
        # Check for submission file argument
        if len(sys.argv) > 1:
            submission_path = Path(sys.argv[1])
        else:
            # Use default sample submission
            submission_path = Path(Config.SUBMISSIONS_DIR) / "sample_submission.json"
        
        # Check if submission file exists
        if not submission_path.exists():
            logger.error(f"Submission file not found: {submission_path}")
            logger.info("Please create a submission file or specify a path")
            logger.info(f"Example: python -m src.main {submission_path}")
            return 1
        
        # Load submission
        logger.info(f"Loading submission from {submission_path}")
        with open(submission_path) as f:
            submission_data = json.load(f)
        
        submission = Submission(**submission_data)
        logger.info(f"Loaded submission {submission.submission_id} for team {submission.team_id}")
        
        # Run evaluation
        logger.info("Starting evaluation workflow...")
        workflow = EvaluationWorkflow()
        result = await workflow.run(submission)
        
        # Save output
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"eval_{submission.submission_id}_{timestamp}.json"
        output_path = Path(Config.OUTPUTS_DIR) / output_filename
        
        logger.info(f"Saving results to {output_path}")
        with open(output_path, 'w') as f:
            json.dump(result.model_dump(), f, indent=2)
        
        # Print summary
        print("\n" + "="*80)
        print("EVALUATION COMPLETE")
        print("="*80)
        print(f"\nSubmission ID: {result.submission_id}")
        print(f"Team ID: {result.team_id}")
        print(f"\nComposite Score: {result.composite_score}/100")
        print(f"\nSelected Rubrics:")
        for rubric in result.selected_rubrics:
            print(f"  - {rubric.rubric_name}")
        
        print(f"\nSurface Skills:")
        for skill in result.surface_skills:
            print(f"  - {skill.skill_name}: {skill.percentile}th percentile")
        
        print(f"\nFeedback:")
        print("-" * 80)
        print(result.feedback)
        print("-" * 80)
        
        print(f"\nFull results saved to: {output_path}")
        print("="*80 + "\n")
        
        return 0
        
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        return 1
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in submission file: {e}")
        return 1
    except Exception as e:
        logger.error(f"Error during evaluation: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        sys.exit(0)
