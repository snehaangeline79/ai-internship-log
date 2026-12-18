import json
import sys
from datetime import date
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

def get_text(message):
    """Return only the answer text, skipping tool blocks."""
    return "".join(b.text for b in message.content if b.type == "text")

# THE TOOL FUNCTION
def get_today():
        """ Returns today's date and weekday, e.g. '2026-12-18 (Friday)'."""
        today = date.today()
        return f"{today.isoformat()} ({today.strftime('%A')})"
# THE TOOL SCHEMA
tool_schema = [
    {
        "name": "get_today",
            "description": "Returns today's date and weekday in the format "
                           "'YYYY-MM-DD (Weekday)'. Use it to turn relative dates like "
                           "'Thursday', 'Friday the 12th' or 'next Monday' into real dates.",
            "input_schema": {"type": "object", "properties": {}}
    }
]
def run_tool(name,tool_input):
    if name == "get_today":
        return get_today()

SYSTEM = "You extract meeting information. You reply with valid JSON only, no other text."

def build_prompt(text):
    return f"""Read the text below and return JSON in exactly this format:
{{
  "summary": "2-3 sentences",
  "action_items": [
    {{"owner": "name", "task": "what they will do",
      "due_as_written": "the date words used in the text, or null",
      "due_date": "YYYY-MM-DD, or null"}}
  ],
  "date_notes": ["any unclear or conflicting dates, explained"]
}}
Rules:
- Use only information in the text. Don't add anything.
- Turn weekday names and other relative dates into real YYYY-MM-DD dates
  counted from the meeting date stated in the text (assume the next date on or
  after the meeting date that matches).
- The year is often missing. Call the get_today tool to get the current year,
  and assume the meeting happened on the most recent date that is not in the future.
- Only if the text gives no meeting date at all, count from today's date instead
  and say so in date_notes.
- If a date is unclear or conflicts (e.g. a weekday that doesn't match the day
  number), set due_date to null and explain it in date_notes.
- If no due date is stated, use null for both date fields.

Text:
\"\"\"
{text}
\"\"\""""

def summarise(path, max_steps=5):
    # 1. Read the file
    with open(path, encoding="utf-8") as f:
        text = f.read()

    messages = [{"role": "user", "content": build_prompt(text)}]
    total_in = total_out = 0
    # 3. Call Claude
    for step in range(max_steps):  
        response = client.messages.create(
            model="claude-haiku-5-5",
            max_tokens=2000,
            system=SYSTEM,
            tools = tool_schema,
            messages=messages,
    )
        total_in += response.usage.input_tokens
        total_out += response.usage.output_tokens
        # No tool requested → this is the final answer
        if response.stop_reason != "tool_use":
            reply = get_text(response).strip()
            reply = reply.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            return json.loads(reply), total_in, total_out

        # Claude asked for a tool: keep its full reply, run the tool, send back the result
        messages.append({"role": "assistant", "content": response.content})
        results = []
        for block in response.content:
            if block.type == "tool_use":
                output = run_tool(block.name, block.input)
                print(f"🔧 Claude called {block.name} → {output}")
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": str(output),
                })
        messages.append({"role": "user", "content": results})

    raise RuntimeError("Stopped: too many tool steps.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python summarise_file.py <file.txt>")
        sys.exit(1)

    result, tokens_in, tokens_out = summarise(sys.argv[1])
    print(json.dumps(result, indent=2))
    print(f"\nTokens: {tokens_in} in, {tokens_out} out (all calls together)")