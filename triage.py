import json
import anthropic

client = anthropic.Anthropic()

SYSTEM_PROMPT = (
    "You are a triage assistant. You classify customer messages. "
    "Respond with ONLY valid JSON and no other text, in exactly this shape: "
    '{"category": "billing|technical|account|other", '
    '"urgency": "low|medium|high", '
    '"summary": "one sentence summarizing the message"}'
)

ALLOWED_CATEGORIES = {"billing", "technical", "account", "other"}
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
    raise ValueError("Model never returned valid JSON")

if __name__ == "__main__":
    test_message = input("Enter the customer message: ")
    result = triage(test_message)
    print(result)