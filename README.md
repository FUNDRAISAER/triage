# Ticket Triage API

Classifies customer messages by category and urgency using Claude,
validates the output, and stores results in SQLite.

## Setup
1. Create a virtual environment and activate it
2. `pip install -r requirements.txt`
3. Set your key: `$env:ANTHROPIC_API_KEY="your-key"` (PowerShell)

## Run
`python -m uvicorn app:app --reload`
Open http://127.0.0.1:8000/docs and try POST /triage.

## How it works
1. API receives a message
2. Claude returns JSON (category, urgency, summary)
3. Output is validated; invalid replies are retried up to 3 times
4. Valid results are saved to SQLite

## Design choices
- Validation guardrails: the model's output is never trusted blindly
- Parameterized SQL queries to prevent SQL injection
- API key read from an environment variable, never stored in code
