# Day 7: Calling an LLM from Python

## What I built
- `day7_api.ipynb`: first API calls, cost calculation, system prompt, multi-turn conversation, temperature experiment
- `summarise_file.py`: reads a text file and returns JSON with a summary and action items (`python summarise_file.py meeting.txt`)
- API key kept in `.env`, which is listed in `.gitignore` so it never goes to GitHub

## Key ideas
- API: a way for my code to send requests to Claude and get answers back
- SDK: the `anthropic` Python package that handles the API details for me
- API key: identifies me and decides which account pays, so it must stay secret
- No memory: each API call is separate; for a conversation I resend the whole history every time

## Tokens
- My first call: 21 input tokens, 88 output tokens
- In a conversation, input tokens grow each turn because the full history is resent

## Cost per call
- Haiku 5.5: $0.10 per million input, $0.50 per million output tokens
- My call cost: $0.000046  (Sonnet 5.5: $0.000952, Opus 5.5: $0.001904)
- Example: 20 in + 80 out on Haiku 5.5 ≈ $0.000042, about 24,000 calls per $1
- Output tokens cost 5× input, so shorter answers are cheaper

## Temperature
- The Claude API no longer accepts temperature so I tested it on a
  local Hugging Face model, SmolLM2-360M-Instruct.
- At 0.2: Try 2 and 3 were identical, Try 1 very similar (consistent, predictable)
- At 1.5: all three different; one invented a name ("Potion Pals"); one did not make sense ("? * *Pick the one that app")  (varied, but can break down)
- Takeaway: low temperature for consistent tasks (extraction, JSON, sorting); moderate for creative ones; too high gives output that does not make any sense.