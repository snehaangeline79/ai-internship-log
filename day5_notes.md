# Day 5: How LLMs work

## Course: AI capabilities and limitations (Claude Academy)

### Module 1: Getting started
- What "AI" means in this course: 
Generative AI i.e., it produces new content rather than categorizing existing content: text, images, code, audio, video.
- Pretraining:
Generative AI is trained on massive amounts of data to learn patterns, making it a Model
- Fine-tuning: 
The model is then refined to be broadly safe, ethical, and helpful, making it a good AI Assistant.
- How an AI gets its character: 
pretraining and fine-tuning together shape a model into an assistant. Pretraining gives it knowledge and language skills. Fine-tuning gives it its personality, tone and values: how it responds, not just what it knows.

### Module 2: Next-token prediction
- What a token is: 
a small chunk of text the model reads and writes in.
- How an answer is built: 
one token at a time. The model looks at everything so far, predicts and adds the most likely next token and this is repeated until the answer is done.
- Where it works well: 
common, well-known patterns that appear often in its training. the more often it has visited a pattern, the more reliable it is.
- Why it can sound right but be wrong: 
an LLM predicts what text usually comes next, not what's true, so it's reliable for common knowledge and riskier for rare, specific or exact details

### Module 3: Knowledge
- What the model knows well: 
AI models learns by reading enormous quantities of text, mostly drawn from the internet, public data sets, and other written sources. It knows all the data that it has ever been exposed to.
- Where it's weak: The limitation zone: 
rare topics, post-cutoff events, niche domains, local knowledge (anything besides the training i.e, after the knowledge cutoff)
- Knowledge cutoff: 
Training for the model ends on a specific date and that date's called the 'knowledge cutoff.' Everything that happened after that moment isn't a part of the model's knowledge.
- When to give it my own sources: 
When the information is after the knowledge cutoff, private/ internal, need exact details or niche topics.

### Module 4: Working memory
- Context window: 
Everything the AI is paying attention to lives inside a fixed-size workspace called the context window. It can only attend to whatever is in there.
- What gets lost in long inputs: 
lost-in-the-middle effect: Material buried deep in the middle of a very long input tends to carry less weight than material at the beginning or the end.
- Why a new chat doesn't remember old ones: the model can only see what is there in its current context window. So when a new chat is started, the context window starts empty, so the earlier conversation isn't there to read.

### Module 5: Steerability
- Instructions it follows reliably: clear, specific tasks with specified format, length, tone, audience, the role, context and intructions backed up by examples.
- Instructions it struggles with: vague, only negative ones, long prompts, conflicting instructions.
- How to rewrite them: Keep concrete, verifiable instructions near the task. Short and checkable beats long and ambiguous.

### Module 6: Putting it together
- How the four properties interact:
Knowledge + prediction: if the AI doesn't know a fact, prediction still produces a fluent answer, so the gap gets filled with a plausible guess (hallucination).
Working memory + steerability: in a long chat, an early instruction can drift out of focus or get lost,so the model stops following it.
Working memory + knowledge: if I paste a source but it's too long, parts get missed, and the model falls back on its own (possibly outdated) knowledge.
Steerability + prediction: a vague prompt leaves many likely continuations, so the answer goes in a direction that could not be intended.
- How to diagnose a strange answer: analyse which property failed and fix it.  
- Quiz score: 10/10

## Karpathy talk: Intro to LLMs
- The two files: 
1. Parameter file: 70 billion parameters, 2 bytes each so 140GB
2. Run file: 500 lines of C code that uses the parameters and runs the model
- Training = compressing the internet: 
Lossy compression of the Internet: collect a large chunk of the internet, procure a GPU cluster, days of time and millions of dollars, compressed into those parameters. 
- Why it "dreams": 
after pretraining, the base model just keeps generating text that looks like the internet documents it learned from.Because training was "lossy compression", it remembers patterns, not exact facts, so it fills in details with whatever sounds plausible. Some of what it "dreams" is true and some is invented, and it can't tell which is which. That is hallucination i.e., it predicts likely text, not checked facts.
- Three training stages:
1. Pretraining
2. Finetuning: training on many example conversations, written by people, shows the model what a helpful answer looks like
3. Human Feedback(Comparisons): people compare two answers and pick the better one, and the model is tuned towards the preferred style. Makes answers more helpful, and is also why it can be overly agreeable when pushed back on.
- Tool use:
instead of answering everything from memory, the LLM can use tools like searching the web for up-to-date facts, using a calculator for maths, writing and running Python code to analyse data or make a chart, and generating images. The model decides when a tool is needed, uses it, and builds its answer from the result.
- LLM as an OS:
LLM is like the kernel process of an emerging operating system i.e, the model is like the CPU, the context window is like RAM, and the internet and files are like the disk. Around it are tools (browser, calculator, code), and it can see and hear(images, audio). The LLM coordinates all of these to complete a task, the way an OS coordinates programs.
- Security risks (jailbreak, prompt injection, data poisoning):
Jailbreak: tricking a model into breaking its rules, e.g. through role-play or encoded text like Base 64 encoding, Universal Transferable Suffix
Prompt Injection: hidden prompt/ instructions inside a web page or document that the model reads and follows.
Data poisoning: presence of a trigger word in a prompt that was in the training data corrupts the model

## Practice: vague vs detailed prompt
- Task: 
To write an email to my mentor to give updates about my first week in office
- Vague prompt: 
Write an email about my internship
- Answer (summary): 
Claude wrote three common vague versions: applying for an internship, thanking your supervisor, and asking for a completion certificate and left all important parts for me to fill.
- Detailed prompt: 
write a short email to my mentor Paritosh Sir to give updates and summarise my first week as an intern at Caizin. Mention that i have completed my tasks for the first week that was to complete Python Sections 1 to 5, Pandas basics, my first Regression models and the Claude academy course on AI Capabilities and limitations. Include one thing I found hard and one question for our Friday demo. Keep it under 150 words, friendly but professional, with a clear subject line.
- Answer (summary):
specific and accurate with the right lenght, names, roles and intent of the email. 
- What changed and why:
Specific vs generic: the vague answer were 3 generic internship emails with placeholders like [Name] and [Company]. The detailed answer used my real work (Python, pandas, regression results, Claude Academy), because I gave it those facts. With no facts to work from, the model fills gaps with plausible-sounding guesses (next-token prediction).
Right audience and purpose: the vague prompt didn't say who it was for, so the tone was guesswork. Naming my mentor and the reason gave the right tone and focus.
Length and format: the vague answer did not have a desired length. "Under 150 words" and "a subject line" made it short and ready to send.
Less editing needed: I would have had to rewrite most of the vague answer, while the detailed one was almost ready to use.
The model can only use what's in its context window. Clear, specific instructions and my own facts gave a far better result than a short vague prompt.