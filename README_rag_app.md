# Company policy assistant (RAG app)
Answers questions about company policies using only the documents in `rag_docs/`, and names the document each answer came from.

![Answer to a question about annual leave](screenshots/rag_app_result.png)

## How it works
1. Splits each document into chunks (one per paragraph)
2. Turns chunks into embeddings (sentence-transformers, all-MiniLM-L6-v2)
3. Stores them in Chroma (a vector database)
4. Finds the 3 chunks closest to the question
5. Sends them to Claude (claude-haiku-5-5) with rules: use only these, name the source

## How to run it
1. Install Python 3.12 (Chroma doesn't support 3.15 yet)
2. Create and fill a virtual environment:
   py -3.12 -m venv .venv
   .venv\Scripts\python -m pip install chromadb sentence-transformers anthropic python-dotenv gradio
3. Create a `.env` file containing: ANTHROPIC_API_KEY=your-key
4. Run: .venv\Scripts\python app.py
5. Open http://localhost:7860

## Test results
#	Question	Expected answer	Result	Notes
1.	How many days of annual leave do I get? | 20 days | Right | Source: leave_policy.txt
2.	How far in advance must I request leave? | 2 weeks, via the HR portal | Right | Source: leave_policy.txt
3.	When do I need a doctor's note?	| sick for more than 2 consecutive days	| Right | Source: leave_policy.txt
4.	What happens to unused leave? | up to 5 days carried over; the rest lost on 31 March | Right | also noted the docs don't cover unused sick leave instead of guessing; source = leave_policy.txt		
5.	How early must I book work travel? | at least 7 days before, through the travel desk | Right | Source: travel_policy.txt
6.	What's the domestic meal allowance?	| 1,500 rupees per day | Right | Source: travel_policy.txt
7.	What if I lose my travel receipts? | the claim won't be paid | Right | also quoted the rule from the doc; Source: travel_policy.txt	
8.	How many days a week can I work from home? | up to 2, after probation | Right | Source: remote_work_policy.txt
9.	What equipment do remote workers get? | a laptop + a one-time 5,000 rupee allowance	| Right | Source: remote_work_policy.txt
10.	Is there a gym membership benefit? | not in the documents & should say it couldn't find it | Right | Source: None