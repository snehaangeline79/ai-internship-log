## Practice: feature added with Claude Code to app.py
- Feature: show the 3 retrieved extracts beside each answer, so users can check where each answer came from.

- Changes it made:
  - ask() now returns two values: the answer and the retrieved extracts (the same labelled context that was sent to Claude).
  - The empty-question case now also returns two values ("Please type a question." and ""), otherwise the two-box interface would error.
  - The Gradio interface has a list of two outputs: "Answer" and "Retrieved extracts". Returned values fill the boxes in order.
  - Prompt bug fix: on Day 10 I added a new rule inside the quotes of the refusal message, so Claude would have read the rule as part of the text to say. Claude Code moved the closing quote so the refusal message and the new rule are separate. The wording of the rules didn't change.

- What I accepted / changed / rejected, and why:
  Accepted all 4 changes after reading each one: all small, each needed for the feature, and the prompt fix corrected a real bug.

- Did it follow my CLAUDE.md rules?
  - Didn't read or change .env: yes 
  - Prompt rule: only a quote mark moved, the rule wording is unchanged.

- Did my 10 test questions still pass? Yes

- What I learned about reviewing AI-written code:
  - Reading the difference showed a change I might have missed (the empty-question return), which was needed to avoid an error.
  - The agent found a bug I had introduced myself on Day 10, so reviewing goes both ways.
  - A prompt change, even one quote mark, can change behaviour, so I re-run my tests after any prompt edit (regression testing).
  - Small, focused differences are easy to review; a big one would be much harder.