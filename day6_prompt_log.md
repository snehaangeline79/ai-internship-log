## Task 1: Summarise a meeting transcript

### Version 1
Prompt: summarise this meeting transcript
Output (summary or paste): 
structured summary with status, risks, action table, notes. Caught that "Friday the 12th" doesn't match the calendar.
What was wrong:
added its own risks and an inferred "today" date.longer than needed. 
no fixed format, so it could vary each time.
no audience given.

### Version 2 (final)
Prompt: Summarise the meeting transcript above for team members who missed it.
Format exactly like this:
Decisions – bullet points
Action items – a table with columns: Owner | Task | Due date
Open questions – bullet points (write "None" if there are none)
Rules:
Use only information stated in the transcript. Don't add risks or assumptions.
Copy due dates as written. If a date looks inconsistent or unclear, list it under Open questions.
Keep it under 120 words.
Output: 
Decisions / Action items table / Open questions, in the exact format.
What changed and why: 
Gave an audience - right level of detail
Fixed the format - same layout every time, reusable
"Only information stated" - no invented risks or dates (less hallucination)
Asked for unclear dates as questions - problems flagged, not guessed
Word limit - short

## Task 2: Pull fields from an email into JSON

### Version 1
Prompt: Get the important info from this email as JSON.
Output: valid JSON, details extracted correctly.
What was wrong:
It chose its own field names and nesting → could change with each email
Dates had no year or standard format ("3 Dec")
"before 15 Dec" became just "15 Dec"
Made-up label for issue_type ("wrong_item_colour")
Extra fields I didn't need (subject, location)

### Version 2 (final)
Prompt:
Extract information from the customer email below into JSON.
Use exactly these fields:
{
  "customer_name": string,
  "email": string,
  "phone": string,
  "order_id": string,
  "order_date": "YYYY-MM-DD",
  "issue_type": one of ["wrong_item", "damaged", "missing", "late_delivery", "refund", "other"],
  "issue_summary": string (one sentence),
  "requested_action": string,
  "needed_by": "YYYY-MM-DD"
}
Rules:
Use only information in the email. If a field isn't mentioned, use null.
Assume dates are in 2026.
Return only the JSON, no other text.
Email:
Subject: Order issue - #A1042
Hi, I ordered a blue backpack (order #A1042) on 3 Dec and received a black one.
Can you send the right colour? I'm in Pune and need it before 15 Dec.
Thanks, Ria (ria@example.com, 98765 43210)
Output: 
exactly the 9 fields I listed, dates as YYYY-MM-DD, issue_type from my list, JSON only.
What changed and why:
Gave exact field names - same structure for every email
Fixed date format - dates a program can use
Fixed list for issue_type - no made-up labels
"Use null if missing" - no guessing
"Only the JSON" - can be used directly by code

## Task 3: Sort support tickets into categories

### Version 1
Prompt: 
Categorise these tickets.
Output: 
table with its own categories and sub-categories, plus a summary and priority advice.
What was wrong:
Made-up category names → could change each time
Added sub-categories, a summary and priorities I didn't ask for
No fixed format
Borderline tickets (refunds, shipping questions) decided differently each time

### Version 2 (final)
Prompt: Sort each support ticket below into exactly one category.
Categories (use only these):
Billing: charges, payments, refunds
Technical: app crashes, bugs, errors
Account: login, password, profile settings
Shipping: delivery, address, shipping locations
Other: anything that doesn't fit the above
Example:
Ticket: "My card was declined at checkout."
Result: | 0 | Billing | Payment failed |
Output: only a table with columns: # | Category | Reason (max 5 words).
No summary or extra text.
Tickets:
1. I was charged twice for my subscription this month.
2. The app crashes every time I open the camera.
3. How do I change my delivery address?
4. Refund still not received after 10 days.
5. Can't log in, it says my password is wrong but I just reset it.
6. Do you ship to Sri Lanka?
Output: 
table with #, Category, Reason. Only my 5 categories, one per ticket, no extra text.
What changed and why:
Fixed list of categories - same labels every time
Definitions for each - tricky tickets sorted by my rules
"Exactly one category" - no sub-categories
Example - right output style
Table only - clean output, ready to use

## What I learned across all three tasks
Vague prompts let the model choose the format, labels and extras, so results vary and sometimes include guesses. Good prompts say who it's for, give an exact
format, fixed options, rules for missing or unclear info, and ask for no extra text. Each final version took one round of checking (discernment) and improving (description): the Description-Discernment loop.