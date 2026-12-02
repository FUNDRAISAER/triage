import json
import anthropic

client =anthropic.Anthropic()

def triage(message: str) -> dict:
    response = client.completions.create(
        model="claude-sonnet-4-6",
        max_tokens=300,
        system=(
            "You are a triage assistant. You classify customer messages. Respond with ONLY valid JSON, "
            'no other text: {"category": "billing|technical|account|other",} '
            '"urgent" "low|medium|high" "summary": "<sumarize the message in one sentence.> '
        ),
        prompt=(
            f"Customer message: {message}\n\n"
            "Classify the message into one of the following categories: billing, technical, account, or other. "
            "Determine the urgency of the message as low, medium, or high. "
            "Provide a brief summary of the message in one sentence."
        ),
        messages=[
            {"role": "user", "content": message}
        ]
    )
    return json.loads(response.completions[0].text.strip())

if __name__ == "__main__":
    test_message = input("Enter the customer message: ")
    result = triage(test_message)
    print(result)