import json
import sys
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

SYSTEM = "You extract meeting information. You reply with valid JSON only, no other text."

def summarise(path):
    # 1. Read the file
    with open(path, encoding="utf-8") as f:
        text = f.read()

    # 2. Build the prompt 
    prompt = f"""Read the text below and return JSON in exactly this format:
{{
  "summary": "2-3 sentences",
  "action_items": [
    {{"owner": "name", "task": "what they will do", "due": "as written, or null"}}
  ]
}}
Rules:
- Use only information in the text. Don't add anything.
- If a due date isn't stated, use null.

Text:
\"\"\"
{text}
\"\"\""""

    # 3. Call Claude
    message = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=800,
        system=SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )

    # 4. Turn the reply into a Python dict
    reply = "".join(b.text for b in message.content if b.type == "text").strip()
    reply = reply.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(reply), message.usage


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python summarise_file.py <file.txt>")
        sys.exit(1)

    result, usage = summarise(sys.argv[1])
    print(json.dumps(result, indent=2))
    print(f"\nTokens: {usage.input_tokens} in, {usage.output_tokens} out")