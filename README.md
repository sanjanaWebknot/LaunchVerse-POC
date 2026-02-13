# LaunchVerse AI Evaluation Pipeline - POC

An AI-powered evaluation system for assessing student submissions using AAC&U VALUE rubrics with LangGraph orchestration.

## Overview

This system evaluates student submissions across multiple competency dimensions using:
- **8 AAC&U VALUE Rubrics** (Critical Thinking, Problem Solving, Creative Thinking, etc.)
- **AI-powered assessment** using LLMs (OpenAI/Anthropic)
- **Multi-level scoring**: Level assignment (L1-L4) + Latent quality scoring (0.0-1.0)
- **Percentile conversion** for cohort-relative performance
- **Evidence-based feedback** with specific citations

## Features

✅ **Automated Rubric Selection**: AI selects 2-4 most applicable rubrics per submission  
✅ **Granular Assessment**: Evaluates 4-5 sub-skills per rubric with level descriptors  
✅ **Quality Indicators**: 5-dimensional latent scoring (completeness, precision, coherence, justification, intentionality)  
✅ **Percentile Ranking**: Converts scores to percentile rankings within cohort distribution  
✅ **Composite Scoring**: Weighted aggregation across multiple skills  
✅ **Portfolio-Ready Feedback**: Evidence-cited, constructive feedback for students  

## Project Structure

```
launchverse-eval-poc/
├── src/
│   ├── models/
│   │   ├── schemas.py              # Pydantic data models
│   │   └── rubrics.py              # AAC&U VALUE rubric definitions
│   ├── agents/
│   │   ├── rubric_selector.py      # AI rubric selection
│   │   ├── level_assessor.py       # Level assignment (L1-L4)
│   │   ├── latent_scorer.py        # Latent quality scoring
│   │   └── feedback_generator.py   # Feedback generation
│   ├── engines/
│   │   ├── percentile_engine.py    # Percentile conversion
│   │   ├── aggregation_engine.py   # Score aggregation
│   │   └── evidence_extractor.py   # Citation extraction
│   ├── workflow/
│   │   └── evaluation_graph.py     # LangGraph orchestration
│   ├── utils/
│   │   ├── config.py               # Configuration
│   │   └── logger.py               # Logging
│   └── main.py                     # Entry point
├── data/
│   ├── submissions/                # Input submissions
│   └── outputs/                    # Evaluation results
├── tests/
│   └── test_evaluation.py          # Unit tests
├── requirements.txt
├── .env.example
└── README.md
```

## Installation

### 1. Clone and Setup

```bash
cd /Users/2nc_chair/Developer/LaunchVerse-POC
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env and add your API keys
```

Required environment variables:
```
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
MODEL_NAME=gpt-4o
```

## Usage

### Run Evaluation

```bash
# Use default sample submission
python -m src.main

# Or specify a submission file
python -m src.main data/submissions/your_submission.json
```

### Run Tests

```bash
pytest tests/ -v
```

## Scoring System

### Level Assignment (L1-L4)

Each sub-skill is assigned a level based on AAC&U VALUE descriptors:
- **L1**: Emerging (0-15th percentile range)
- **L2**: Developing (15-45th percentile range)
- **L3**: Proficient (45-85th percentile range)
- **L4**: Advanced (85-100th percentile range)

### Latent Quality Score (0.0-1.0)

Within each level, work is scored on 5 indicators:
1. **Completeness**: How fully does it meet level expectations?
2. **Precision**: How clean and correct is the execution?
3. **Coherence**: Is it internally consistent?
4. **Justification**: How well aligned to the task?
5. **Intentionality**: Does it appear deliberate?

### Percentile Conversion

**Formula**: `Percentile = Level_Floor + (Latent_Score × Level_Range)`

**Example**:
- Level: L3 (range 45-85)
- Latent Score: 0.7
- Percentile: 45 + (0.7 × 40) = **73rd percentile**

### Aggregation

1. **Sub-skills → Surface Skill**: Simple average of sub-skill percentiles
2. **Surface Skills → Composite**: Weighted sum using predefined weights

**POC Weights**:
- Critical Thinking: 40%
- Problem Solving: 35%
- Creative Thinking: 25%

## Submission Format

Create a JSON file in `data/submissions/`:

```json
{
  "submission_id": "SUB_001",
  "team_id": "TEAM_ALPHA",
  "challenge_description": "Your challenge description...",
  "submission_text": "The full submission text...",
  "team_members": [
    {
      "member_id": "M001",
      "member_name": "Alice Chen",
      "contribution_description": "Led research and design..."
    }
  ]
}
```

## Output Format

Results are saved to `data/outputs/` as JSON:

```json
{
  "submission_id": "SUB_001",
  "team_id": "TEAM_ALPHA",
  "selected_rubrics": [...],
  "surface_skills": [
    {
      "skill_name": "Critical Thinking",
      "percentile": 76.4,
      "sub_skills": [...]
    }
  ],
  "composite_score": 76.6,
  "feedback": "Evidence-based feedback...",
  "timestamp": "2026-02-13T11:15:33"
}
```

## Development

### Adding New Rubrics

1. Add rubric definition to `src/models/rubrics.py`
2. Update `SKILL_WEIGHTS` in `src/engines/aggregation_engine.py`

### Customizing Scoring

- **Percentile ranges**: Edit `COHORT_DISTRIBUTION` in `src/engines/percentile_engine.py`
- **Composite weights**: Edit `SKILL_WEIGHTS` in `src/engines/aggregation_engine.py`
- **LLM settings**: Edit `src/utils/config.py`

## Tech Stack

- **Python 3.11+**
- **LangGraph 0.2.0** - Workflow orchestration
- **LangChain 0.3.0** - LLM interactions
- **Pydantic 2.8.0** - Data validation
- **OpenAI/Anthropic APIs** - Language models

## Roadmap

- [ ] Implement proper JSON parsing for LLM responses
- [ ] Add LangGraph state management
- [ ] Implement batch evaluation
- [ ] Add visualization dashboard
- [ ] Create API endpoints
- [ ] Add more rubrics
- [ ] Implement calibration system
- [ ] Add human-in-the-loop review

## License

MIT

## Contact

For questions or issues, please contact the LaunchVerse team.
