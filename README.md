# ai-internship-log
Notebooks and code from my AI internship at Caizin. I built three apps with Python, Claude and Gradio, and the daily notebooks and notes show how I got there.

## The apps

| App | What it does | Code | Details |
|---|---|---|---|
| Company policy assistant | Answers questions from policy documents and names its source (RAG) | [`app.py`](app.py) | [README](README_rag_app.md) |
| Meeting notes assistant | Turns a meeting transcript into a summary and action items with real due dates | [`meeting_app.py`](meeting_app.py) | [README](README_meeting_app.md) |
| Chat with your CSV | Answers questions about any CSV, with a chart and the steps it took | [`csv_app.py`](csv_app.py) | [README](README_csv_app.md) |

Each app's README explains how to run it. All three need an Anthropic API key in a `.env` file.

### Company policy assistant
[![Company policy assistant answering a question about annual leave](screenshots/rag_app_result.png)](README_rag_app.md)

### Meeting notes assistant
[![Meeting notes assistant showing a summary and action items](screenshots/meeting_app_result.png)](README_meeting_app.md)

### Chat with your CSV
[![Chat with your CSV showing an answer and a bar chart](screenshots/csv_app_result_fixed.png)](README_csv_app.md)

## Daily work
Notebooks are named `dayN_*.ipynb` and notes `dayN_notes.md`, for example [Day 7: calling Claude from Python](day7_api.ipynb) and [Day 9: RAG](day9_rag.ipynb).
