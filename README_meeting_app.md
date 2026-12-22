# Meeting notes assistant (capstone)
Upload or paste a meeting transcript and get a short summary plus a table of action items: **owner, task and a real due date**. Relative dates like "Thursday" or "Friday the 12th" are turned into real calendar dates, and unclear dates are flagged instead of guessed.

Built in weeks 3-4 of my internship. It builds on Day 7 (Claude API), Day 10 (Gradio web app) and Day 13 (tool use).

![Result for meeting.txt](screenshots/meeting_app_result.png)

## Features
- Paste text, or upload a `.txt`, `.vtt` (Teams/Zoom captions) or `.docx` (Teams transcript) file
- Summary in 2-3 sentences
- Action items table: owner, task, due date, and the date words as written
- Real due dates, counted from the meeting date, using a `get_today` tool
- Notes that explain unclear dates and owners (e.g. "Friday the 12th" when the 12th is a Saturday)
- Download the results as CSV (for Excel) or Markdown (for meeting notes)

## How it works
1. **Read the file.** `.vtt`: timestamps are dropped and lines become "Name: text". `.docx`: the text is read from `word/document.xml` inside the file (a .docx is a zip folder), so no extra library is needed.
2. **Send it to Claude** (`claude-haiku-5-5`) with a prompt that asks for JSON only, in a fixed format, with rules (see below).
3. **Tool use.** The transcript usually says "9 Dec" with no year, so Claude calls the `get_today` tool to find the current year. My code runs the tool and sends the result back (the tool loop from Day 13).
4. **Parse the JSON** (`parse_json` finds the `{ ... }` even if Claude adds extra text).
5. **Show it** in a Gradio page and save the CSV and Markdown downloads.

The core is one function, `analyse_transcript(text)`: text in, JSON out. The web page and the terminal command are just two ways of calling it.

## Prompt rules (what I had to fix while testing)
| Rule | Why I added it |
|---|---|
| Count relative dates from the **meeting date**, not today | "Thursday" in a 9 Dec meeting means 10 Dec, not next week |
| If a weekday and day number conflict, leave the date empty and explain | "Friday the 12th" was a Saturday in 2026 |
| "End of week" = Friday of the meeting's week, always filled in and flagged | Rohan's "by end of week" got a date in some runs and none in others |
| The owner is whoever **does** the task | "I'll ask Karan to send the plan" is Karan's task (Meera to chase) |
| Include **implied** tasks | "Dev can start the pricing page once copy lands" was missed at first |
| No named person: use the team name, or "Unassigned" | Stops the model guessing an owner for "let's book a call" |
| One item per promise, short task text | "Look at the bug" and "have a fix by Wednesday" are one task |

## How to run it
1. Python 3.12 and a virtual environment:
   ```
   py -3.12 -m venv .venv
   .venv\Scripts\python -m pip install anthropic python-dotenv gradio
   ```
2. Create a `.env` file containing: `ANTHROPIC_API_KEY=your-key` (never put the key in the code; `.env` is in `.gitignore`)
3. Web page: `.venv\Scripts\python meeting_app.py`, then open http://localhost:7860
4. Terminal (prints the JSON): `.venv\Scripts\python meeting_app.py meeting.txt`

## Test results
| # | Transcript | What it tests | Result |
|---|---|---|---|
| 1 | `meeting.txt` | Relative dates, weekday/day conflict, implied task, "ask someone else" | Right: Thursday = 10 Dec, Friday the 12th flagged, pricing page task found, Karan owns the tracking plan |
| 2 | `transcripts/standup_15dec.txt` | "Get Rohan to…", "end of week", "next Monday" | Right: Rohan owns release notes (Asha to chase), "end of week" = Fri 18 Dec, dates counted from 15 Dec |
| 3 | `transcripts/teams_standup_15dec.docx` | Same stand-up as a Teams Word file, plus owner rules | Right: same dates as the .txt version; Vikram has one item, QA owns the retest, the merge task is Unassigned, "end of week" = 18 Dec (flagged) |
| 4 | `transcripts/client_call_no_date.txt` | No meeting date at all | Right: counted from today and said so in the notes; "next Friday" flagged as possibly ambiguous |
| 5 | `transcripts/teams_relaunch_9dec.vtt` | Teams caption file | Right: speakers and dates read correctly from the captions |

![Teams .docx result](screenshots/teams_docx_result.png)

## Limitations and next steps
- Teams `.vtt` files don't include the meeting date, so dates are counted from today (the notes say so).
- Results can vary slightly between runs, since it's a language model. When I saw a difference (e.g. "end of week"), I added a rule to the prompt to make it consistent.
- Next: upload an audio recording and transcribe it first (e.g. with Whisper).
