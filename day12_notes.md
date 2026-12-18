# Days 12-13: Agents and tool use

## HF Agents Course, unit 1
- What an agent is: a system that leverages an AI model to interact with its environment in order to achieve a user-defined objective. It combines reasoning, planning, and the execution of actions (often via external tools) to fulfill tasks.
- Tools: It is a function given to the LLM that fulfills a clear objective. 
- Thought → Action → Observation cycle:
The three components work together in a continuous loop. The agent uses a while loop: the loop continues until the objective of the agent has been fulfilled using tool integration and dynamic adaptation.
Thought: Internal Reasoning and planning processes to solve the task.
Action:  Concrete steps an AI agent takes to interact with its environment.
Observation: how an Agent perceives the consequences of its actions.
- ReAct:
It is a key method which combines “Reasoning” (Think) with “Acting” (Act).
It is a prompting technique that encourages the model to think step-by-step and interleave actions (like using tools) between reasoning steps.
This enables the agent to solve complex multi-step tasks by alternating between:
Thought: internal reasoning
Action: tool usage
Observation: receiving tool output

## Claude API tool use
- Defining a tool (name, description, input_schema):
a dict with `name`, `description` and `input_schema`(JSON Schema for its inputs). The description is how Claude decides when to use the tool, so it has to be clear.
- stop_reason "tool_use" and the tool_use block:
every response from Claude has
  a `stop_reason` that says why it stopped writing. "end_turn" means it has
  finished its answer. "tool_use" means it has paused because it wants a tool
  run first. In that case the response contains a `tool_use` block with `id`, `name` and `input`.
- Sending back a tool_result:
add Claude's full reply (`response.content`) as an assistant message, then a user message containing `{"type": "tool_result", "tool_use_id": <id>, "content": <result>}`. The `tool_use_id` links the result to the request.
- Who actually runs the tool? 
my Python code, never Claude.

## Practice: get_today tool added to summarise_file.py

### Why this tool
My week 2 script turns a meeting transcript into JSON action items. Its weak
spot was dates: "Thursday" and "Friday the 12th" stayed vague because the model
didn't know what date it was.

### What I built
- `get_today()`: returns today's date and weekday, e.g. "2026-12-18 (Friday)".
- A tool schema describing it to Claude (no inputs needed).
- `run_tool()`: maps the tool name Claude asks for to the real function.
- A loop: call Claude → if it asks for a tool, run it, send back a tool_result,
  call again → stop when it gives the final JSON.
- New output fields: `due_as_written`, `due_date` (YYYY-MM-DD) and `date_notes`
  for unclear or conflicting dates.
- Kept my earlier fixes: select text blocks by type (skips thinking blocks),
  strip code fences, parse with json.loads.

### Run 1 (relative dates counted from today)
- Claude called the tool: 🔧 get_today → 2026-12-18 (Friday)
- "Thursday" → 2026-12-24 (the next Thursday after today).
- Claude noticed on its own that the meeting was on 9 Dec, so "Thursday"
  probably meant 10 Dec, and asked for it to be confirmed.
- "Friday the 12th" → due_date null; explained the clash (12 Dec 2026 is a
  Saturday).
- Flagged that "9 Dec" had no year and that 2026 was assumed.
- Tokens: 1,942 in + 1,684 out over 2 calls ≈ $0.0010 per run.

### Prompt fix: use the meeting date as the reference
- Added a rule: if the text states a meeting date, calculate relative dates
  from the meeting date, not today.

### Run 2 (after the fix)
- "Thursday" → 2026-12-10 ✅ (counted from the 9 Dec meeting)
- "Friday the 12th" → still null; now named both nearby Fridays (11 or 18 Dec).
- Worked out the year: the most recent 9 Dec that isn't in the future → 2026.
- Noted that the "Monday" check-in isn't an action item and has no confirmed date.
- Side effect: the tracking-plan task moved from Meera ("ask Karan") to Karan
  ("send the plan"). Meera made the commitment and Karan wasn't in the meeting,
  so Meera is the safer owner. Could fix with a rule: "the owner is the person
  who made the commitment in the meeting".
- Tokens: 2,160 in + 1,883 out ≈ $0.0012 per run.