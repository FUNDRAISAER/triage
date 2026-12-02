import json
import anthropic
import sqlite3

DB_FILE = "triage_results.db"

client = anthropic.Anthropic()

SYSTEM_PROMPT = (
    "You are a triage assistant. You classify customer messages. "
    "Respond with ONLY valid JSON and no other text, in exactly this shape: "
    '{"category": "billing|shipping|technical|account|other", '
    '"urgency": "low|medium|high", '
    '"summary": "one sentence summarizing the message"} '
    "Category definitions: "
    "billing = charges, refunds, payments, invoices. "
    "shipping = late, missing, or wrong items. "
    "technical = app or website not working. "
    "account = login, password, profile. "
    "other = anything else, including general questions and sales inquiries."
)

ALLOWED_CATEGORIES = {"billing", "shipping", "technical", "account", "other"}
ALLOWED_URGENCY = {"low", "medium", "high"}

def is_valid(result: dict) -> bool:
    return (
        isinstance(result, dict)
        and result.get("category") in ALLOWED_CATEGORIES
        and result.get("urgency") in ALLOWED_URGENCY
        and isinstance(result.get("summary"), str)
        and len(result["summary"]) > 0
    )

def triage(message: str, retries: int = 3) -> dict:
    for attempt in range(retries):
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=300,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": message}],
        )
        text = response.content[0].text.strip()
        try:
            result = json.loads(text)
        except json.JSONDecodeError:
            continue
        if is_valid(result):
            return result
    raise ValueError("Model never returned valid JSiON")

def init_db():
    conn = sqlite3.connect(DB_FILE)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS TRIAGE_RESULTS (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            category TEXT NOT NULL,
            urgency TEXT NOT NULL,
            summary TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )"""
    )
    conn.commit()
    conn.close()

def save_to_db(message: str, result: dict) -> None:
    conn = sqlite3.connect(DB_FILE)
    conn.execute(
        "INSERT INTO TRIAGE_RESULTS (message, category, urgency, summary) VALUES (?, ?, ?, ?)",
        (message, result["category"], result["urgency"], result["summary"]),
    )
    conn.commit()
    conn.close()
    
if __name__ == "__main__":
    init_db()
    test_message = input("Enter the customer message: ")
    result = triage(test_message)
    save_to_db(test_message, result)
    print(result)