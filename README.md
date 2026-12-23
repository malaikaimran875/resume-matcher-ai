# resume-matcher-ai

Synthetic data for a resume-to-job matcher. Runs on a normal laptop CPU. No paid API keys.

## Setup (Python 3.11 or 3.12)

1. Create and activate a virtual environment:
   - Windows (Command Prompt): `python -m venv .venv` then `.venv\Scripts\activate`
   - Mac/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
2. Install: `pip install -r requirements.txt`
3. Generate data and test: `python src/matcher/data_gen.py` then `pytest`

The seed is fixed at 42, so every run gives identical files in `data/synthetic/`.
