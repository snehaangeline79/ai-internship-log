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
- My first call: ___ input tokens, ___ output tokens
- In a conversation, input tokens grow each turn because the full history is resent

## Cost per call
- Haiku 5.5: $0.10 per million input, $0.50 per million output tokens
- My call cost: $___  (Sonnet 5.5: $___, Opus 5.5: $___)
- Example: 20 in + 80 out on Haiku 5.5 ≈ $0.000042, about 24,000 calls per $1
- Output tokens cost 5× input, so shorter answers are cheaper

## Temperature
- Claude 5.5 models reject the temperature setting, so I used Claude Haiku 4.5
- At 0: ___ (same / similar answers)
- At 1: ___ (more varied answers)
- Low temperature for extraction, JSON and classifying; high for brainstorming