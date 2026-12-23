# Chat with your CSV
Upload a CSV, ask a question in plain English, and get an answer with a chart. Claude picks a pandas tool, the app runs it, and every step is shown so the answer can be checked.

It builds on Day 3 (pandas), Day 10 (Gradio web app) and Days 12-13 (tool use).

![Result for literacy.csv](screenshots/csv_app_result_fixed.png)

## Features
- Works with ordinary CSV files, whatever the columns are (comma, semicolon, tab or `|` separated)
- Light cleaning with a note of what changed: dates, `₹1,200`, `45%`, extra spaces (so "Delhi" and "Delhi " are one city). Blanks are never filled in and rows are never deleted
- Warns you when a column looks partly like numbers or dates but had to stay as text
- Bar and line charts
- "Steps Claude took" box: each tool call, its inputs and its result
- Says so when the file can't answer the question

## How it works
1. **Load and clean** the CSV into a pandas table (`load_csv`).
2. **Ask Claude** (`claude-haiku-5-5`): it gets the question, the column names and the list of tools.
3. **Tool loop** (`ask`): Claude picks a tool, my code runs it and sends the result back, until Claude has the answer.
4. **Show** the answer, chart, steps and how the file was read in a Gradio page.

| Tool | What it does |
|---|---|
| `describe_data` | Blanks, unique values, min, max and common values of each column |
| `show_rows` | The full details of single rows, filtered and sorted |
| `calculate` | Mean, sum, min, max, median or count, per group or overall, with a bar or line chart. Can first combine two columns (average, difference, sum, product), e.g. price × units sold for revenue |

Claude can only use these three tools. It never runs code of its own.

## How to run it
1. Python 3.12 and a virtual environment:
   ```
   py -3.12 -m venv .venv
   .venv\Scripts\python -m pip install anthropic python-dotenv gradio pandas matplotlib
   ```
2. Create a `.env` file containing: `ANTHROPIC_API_KEY=your-key` (never put the key in the code; `.env` is in `.gitignore`)
3. Web page: `.venv\Scripts\python csv_app.py`, then open http://localhost:7860
4. Terminal: `.venv\Scripts\python csv_app.py data.csv "your question"`
5. Tests: `.venv\Scripts\python csv_app_tests.py`

## Privacy
The whole file is not sent to Claude, but column names, statistics and tool results are, and those can include real rows. Don't upload confidential data without permission.

## Test results
The correct answers are worked out in `csv_app_tests.py` with plain pandas, separately from the app.

| # | File | Question | Expected | Result |
|---|---|---|---|---|
| 1 | air_quality | How many rows are in this file? | 4018 | Right |
| 2 | air_quality | Average PM2.5 in Delhi? | 112.24 | Right |
| 3 | air_quality | State with the highest average PM2.5? | Himachal Pradesh, chart | Right, and warned that it is only 1 reading |
| 4 | air_quality | Station with the highest PM10? | Collectorate Building, 305, chart | Right |
| 5 | air_quality | Bar chart of the top 10 states for NO2 | Jharkhand first, chart | Right |
| 6 | literacy | Highest literacy in 2011? | Kerala, 94, chart | Right |
| 7 | literacy | Lowest literacy in 2001? | Bihar, 47, chart | Right |
| 8 | literacy | Average across states and UTs in 2011? | 77.85 | Right, left out the "India" total row |
| 9 | air_quality | PM2.5 in Delhi next year? | Says it can't | Right |
| 10 | literacy | Average rainfall in Kerala? | Says it can't | Right |
| 11 | sample_prices | Month with the highest price? | May, 390, chart | Right |
| 12 | literacy | Highest average literacy till now? | Kerala, 92.43, chart | Usually right (see below) |
| 13 | literacy | Which state improved most, from what to what? | Dadra and Nagar Haveli, 57.63 to 76.24 (+18.61), chart | Right |
| 14 | sample_prices | How did the coffee price change? | Chart | Right |
| 15 | sample_prices | Total revenue? | 70,226 | Right |
| 16 | sample_prices | Product with the most revenue? | Coffee, 40,070, chart | Right |

15 of 16 passed in the latest run. Question 12 failed: "till now" is vague, and Claude used only the latest census (94.00) instead of the average of both. Asked 12 more times, it was right every time. The 16 questions used 93,518 tokens in and 9,230 out, about $0.0009 per question.

I also asked 30 new questions about `literacy.csv` and `air_quality.csv`, twice each: 58 of 60 answers were right. Both wrong answers were to "What is the population of Goa?" (see the limitations).

`sample_prices.csv` is made-up data, used to test months and line charts.

## Limitations and next steps
- Each question stands alone, so "and what about Delhi?" doesn't work. Next: remember the conversation.
- The tools group by one column at a time, combine at most two columns, and don't make forecasts.
- The first line of the file must be the column names.
- Unclear column names can mislead it. `literacy.csv` only says "Census 2011", so it gave Goa's literacy rate (88.7) as its population.
- Grouping treats "Delhi" and "delhi" as different.
- Claude can still pick the wrong column or filter, or describe a correct number badly, so check the steps box.
