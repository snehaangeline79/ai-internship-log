"""Meeting notes assistant (capstone).

Give it a meeting transcript (text). It returns a summary plus action items
(owner, task, due date), using the get_today tool to turn words like
"Friday" or "next Monday" into real dates.

How to run:
    python meeting_app.py               -> opens the web page
    python meeting_app.py meeting.txt   -> prints JSON in the terminal
                                           (.txt, .vtt and .docx all work)
"""
import csv
import json
import os
import re
import sys
import tempfile
import traceback
import zipfile
import xml.etree.ElementTree as ET
from datetime import date
from dotenv import load_dotenv
import anthropic
import gradio as gr

# ---------- Setup ----------
load_dotenv()                      # reads ANTHROPIC_API_KEY from .env (never put the key in code)
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"


def get_text(message):
    """Return only the answer text, skipping tool blocks."""
    return "".join(b.text for b in message.content if b.type == "text")


# ---------- The tool ----------
def get_today():
    """Returns today's date and weekday, e.g. '2026-12-18 (Friday)'."""
    today = date.today()
    return f"{today.isoformat()} ({today.strftime('%A')})"


tool_schema = [
    {
        "name": "get_today",
        "description": "Returns today's date and weekday in the format "
                       "'YYYY-MM-DD (Weekday)'. Use it to turn relative dates like "
                       "'Thursday', 'Friday the 12th' or 'next Monday' into real dates.",
        "input_schema": {"type": "object", "properties": {}},
    }
]


def run_tool(name, tool_input):
    if name == "get_today":
        return get_today()
    return f"Unknown tool: {name}"


# ---------- The prompt ----------
SYSTEM = "You extract meeting information. You reply with valid JSON only, no other text."


def build_prompt(text):
    return f"""Read the meeting transcript below and return JSON in exactly this format:
{{
  "summary": "2-3 sentences",
  "action_items": [
    {{"owner": "name", "task": "what they will do",
      "due_as_written": "the date words used in the text, or null",
      "due_date": "YYYY-MM-DD, or null"}}
  ],
  "date_notes": ["any unclear dates or owners, explained"]
}}
Rules:
- Use only information in the text. Don't add anything.
- The owner is the person who will actually DO the task. If someone says they
  will get another person to do something (e.g. "I'll ask Sam to send the report
  by Monday"), the owner is the person doing it (Sam), the due date is theirs,
  and the task text names who will follow up (e.g. "Send the report (Priya to chase)").
- Include tasks that are clearly implied, not only direct promises. If someone
  says they or their team will do something once something else happens
  (e.g. "Dev can start the login page once the designs land"), that is a task
  for that speaker: put what it waits on in the task text ("..., after ...").
- If a deadline is implied rather than promised (e.g. "without it we'll miss
  the 18th"), use it as the due date and say in date_notes that it was implied.
- Owners: use a person's name from the text. If only a team is named
  (e.g. "QA can retest"), use the team name ("QA"). If nobody is named
  (e.g. "let's book a call", "everything must be merged"), still include the
  task and set the owner to "Unassigned". Never guess an owner.
- One action item per commitment. If one person promises several steps of the
  same job ("I'll look at the bug and have a fix by Wednesday"), make it ONE
  item with the final deadline.
- Keep each task short: an action starting with a verb, at most about 12 words.
  Put explanations (why an owner or date was chosen) in date_notes, not in the task.
- Turn weekday names and other relative dates into real YYYY-MM-DD dates
  counted from the meeting date stated in the text (assume the next date on or
  after the meeting date that matches).
- The year is often missing. Call the get_today tool to get the current year,
  and assume the meeting happened on the most recent date that is not in the future.
- Only if the text gives no meeting date at all, count from today's date instead
  and say so in date_notes.
- If a date is unclear or conflicts (e.g. a weekday that doesn't match the day
  number), set due_date to null and explain it in date_notes.
- Vague but common deadlines always get a date, flagged in date_notes as an
  interpretation: "end of week" / "end of the week" / "by the weekend" = the Friday
  of the meeting's week; "end of month" = the last day of the meeting's month.
- If no due date is stated, use null for both date fields.

Transcript:
\"\"\"
{text}
\"\"\""""


def parse_json(reply):
    """Find the JSON object in Claude's reply and turn it into a dict.
    Taking everything from the first { to the last } also skips ```json fences
    and any sentence Claude writes before or after the JSON."""
    start, end = reply.find("{"), reply.rfind("}")
    if start == -1 or end == -1:
        raise ValueError(f"Claude did not return any JSON. It said:\n{reply}")
    try:
        return json.loads(reply[start:end + 1])
    except json.JSONDecodeError:
        raise ValueError(f"Claude did not return valid JSON. It said:\n{reply}")


# ---------- THE ONE FUNCTION: transcript in, JSON out ----------
def analyse_transcript(text, max_steps=5):
    """Take a transcript as a string. Return a dict with
    summary, action_items, date_notes and tokens."""
    if not text or not text.strip():
        raise ValueError("The transcript is empty.")

    messages = [{"role": "user", "content": build_prompt(text)}]
    total_in = total_out = 0

    for step in range(max_steps):
        response = client.messages.create(
            model=MODEL,
            max_tokens=4000,
            system=SYSTEM,
            tools=tool_schema,
            messages=messages,
        )
        total_in += response.usage.input_tokens
        total_out += response.usage.output_tokens

        # No tool requested -> this is the final answer
        if response.stop_reason == "max_tokens":
            raise RuntimeError("Claude's answer was cut off (max_tokens reached).")
        if response.stop_reason != "tool_use":
            result = parse_json(get_text(response))
            result["tokens"] = {"input": total_in, "output": total_out}
            return result

        # Claude asked for a tool: keep its reply, run the tool, send back the result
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


# ---------- Reading transcript files (.txt, .vtt, .docx) ----------
def read_vtt(path):
    """Teams/Zoom caption file -> plain 'Name: text' lines.
    A .vtt file has a header, then blocks like:
        00:00:05.120 --> 00:00:09.400
        <v Riya Sharma>Design is 80% done.</v>
    We drop the header, cue ids and timestamps, and keep who said what."""
    with open(path, encoding="utf-8-sig") as f:
        lines = f.read().splitlines()

    out = []
    in_cue = False                       # True on the lines just after a timestamp
    for line in lines:
        line = line.strip()
        if "-->" in line:                # a timestamp line starts a new cue
            in_cue = True
            continue
        if not line:                     # a blank line ends the cue
            in_cue = False
            continue
        if not in_cue:                   # header, NOTE lines, cue ids
            continue
        match = re.match(r"<v\s+([^>]+)>(.*)", line)
        if match:
            speaker, said = match.group(1).strip(), match.group(2)
        else:
            speaker, said = None, line
        said = re.sub(r"<[^>]+>", "", said).strip()      # remove leftover tags like </v>
        if not said:
            continue
        # Join a speaker's lines together instead of repeating their name
        if out and speaker and out[-1].startswith(speaker + ": "):
            out[-1] += " " + said
        elif out and not speaker:
            out[-1] += " " + said
        else:
            out.append(f"{speaker}: {said}" if speaker else said)
    return "\n".join(out)


def read_docx(path):
    """Word file -> plain text, one paragraph per line.
    A .docx is really a zip folder; the text lives in word/document.xml,
    inside <w:p> (paragraph) and <w:t> (text) tags. No extra install needed."""
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    paragraphs = []
    for p in root.iter(ns + "p"):
        text = "".join(t.text or "" for t in p.iter(ns + "t")).strip()
        if text:
            paragraphs.append(text)
    return "\n".join(paragraphs)


def read_transcript_file(path):
    """Pick the right reader based on the file's extension."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".vtt":
        return read_vtt(path)
    if ext == ".docx":
        return read_docx(path)
    with open(path, encoding="utf-8-sig") as f:   # .txt and anything else
        return f.read()


def analyse_file(path):
    """Small helper for the terminal: read a transcript file, then analyse it."""
    return analyse_transcript(read_transcript_file(path))


# ---------- The web page (Gradio) ----------
TABLE_HEADERS = ["Owner", "Task", "Due date", "Due (as written)"]


# ---------- Downloads: CSV (for Excel) and Markdown (for notes) ----------
def save_csv(rows, folder):
    """Action items table -> .csv file. utf-8-sig lets Excel show names correctly."""
    path = os.path.join(folder, "action_items.csv")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(TABLE_HEADERS)
        for row in rows:                    # empty cells instead of "—" in Excel
            writer.writerow(["" if c == "—" else c for c in row])
    return path


def save_markdown(summary, rows, notes, folder):
    """Summary + action items table + notes -> one .md file you can paste anywhere."""
    lines = ["# Meeting notes", "", "## Summary", summary, "",
             "## Action items",
             "| " + " | ".join(TABLE_HEADERS) + " |",
             "|" + "---|" * len(TABLE_HEADERS)]
    for row in rows:
        cells = [str(c).replace("|", "/") for c in row]     # a | would break the table
        lines.append("| " + " | ".join(cells) + " |")
    lines += ["", "## Notes", notes, ""]
    path = os.path.join(folder, "meeting_notes.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path


def run_app(pasted_text, uploaded_file):
    """Called by Gradio when you press Submit.
    Uses the uploaded file if there is one, otherwise the pasted text."""
    if uploaded_file:
        text = read_transcript_file(uploaded_file)
    else:
        text = pasted_text or ""

    if not text.strip():
        raise gr.Error("Paste a transcript or upload a file first.")

    try:
        result = analyse_transcript(text)
    except Exception as e:                  # show the problem on the page, not just in the terminal
        traceback.print_exc()               # full details in the terminal, for debugging
        raise gr.Error(f"Something went wrong: {e}")

    # Turn the list of dicts into table rows (one row per action item)
    rows = [
        [
            item.get("owner") or "—",
            item.get("task") or "—",
            item.get("due_date") or "—",
            item.get("due_as_written") or "—",
        ]
        for item in result.get("action_items", [])
    ]
    notes = "\n".join(f"• {n}" for n in result.get("date_notes", [])) or "No notes."
    tokens = result.get("tokens", {})
    usage = f"Tokens used: {tokens.get('input', 0)} in, {tokens.get('output', 0)} out"

    summary = result.get("summary", "")
    folder = tempfile.mkdtemp()             # a fresh temporary folder for this run's files
    files = [save_csv(rows, folder), save_markdown(summary, rows, notes, folder)]

    return summary, rows, notes, files, usage


demo = gr.Interface(
    fn=run_app,
    inputs=[
        gr.Textbox(label="Paste a transcript", lines=12,
                   placeholder="Meeting: Weekly sync, 9 Dec\nRiya: ..."),
        gr.File(label="...or upload a transcript (.txt, .vtt or .docx from Teams)",
                file_types=[".txt", ".vtt", ".docx"], type="filepath"),
    ],
    outputs=[
        gr.Textbox(label="Summary", lines=4),
        gr.Dataframe(headers=TABLE_HEADERS, label="Action items", wrap=True,
                     column_widths=["16%", "52%", "16%", "16%"],   # all 4 columns fit; long tasks wrap
                     interactive=False),
        gr.Textbox(label="Notes (dates and owners)", lines=5),
        gr.File(label="Download (CSV for Excel, Markdown for notes)", file_count="multiple"),
        gr.Textbox(label="Usage"),
    ],
    title="Meeting notes assistant",
    description="Paste or upload a meeting transcript. You get a short summary and a table "
                "of action items with real due dates (relative dates like 'Thursday' are "
                "counted from the meeting date).",
    flagging_mode="never",
)


# ---------- Start ----------
# python meeting_app.py               -> opens the web page
# python meeting_app.py meeting.txt   -> prints JSON in the terminal (handy for testing)
if __name__ == "__main__":
    if len(sys.argv) > 1:
        result = analyse_file(sys.argv[1])
        print(json.dumps(result, indent=2))
    else:
        demo.launch()
