# Day 8: Open models and embeddings

## Course: Hugging Face LLM course, chp 1-2
- pipeline():
It is the easiest way to use a model. A task is picked and it downloads a ready model, then it tokenizes the text, runs the model and turns the scores into readable output.
- Encoder vs decoder vs encoder-decoder:
Encoder: reads and understands the whole text (sentiment, classification, entity recognition, embeddings). eg. BERT.
Decoder: generates text one token at a time (chatbots, writing). GPT-style models, Claude.
Encoder-decoder: reads one text and writes a new one (summarising, translating). eg. T5.
- Tokenizer:
turns text into tokens and then into ID numbers the model understands, and turns IDs back into text (decode). It must be the same tokenizer the model was trained with.
- Bias and limitations:
Models learn from internet text, so they copy its biases. 
Models can also only give labels they were trained on.
- Behind the pipeline: tokenizer - model - post-processing
  text - input_ids - model - logits - softmax - probabilities - label
- input_ids:
each sentence as a list of token ID numbers, Shape (2, N) = 2 sentences, N tokens each.
- Logits and softmax: 
logits are the model's raw scores for each label
Softmax turns them into probabilities between 0 and 1 that add up to 1.
- id2label:
a dictionary in the model's config that maps each position to a label name
- Subword tokenization:
common words stay whole, rare words are split into pieces. This keeps the vocabulary small but still handles any word, and it's why token counts are higher than word counts.
- Padding and attention mask:
models process sentences in batches, but sentences have different lengths, so shorter ones get filler "padding" tokens. The attention mask marks real tokens with 1 and padding with 0, so the model ignores the padding.

## Embeddings
- What an embedding is:
It is a list of numbers that represents what a sentence means.
- Why similar meanings get similar numbers:
the model was trained on lots of text to place sentences that mean the same thing close together, like locations on a map
- How we compare them: 
using cosine similarity, it gives a score for how close two embeddings are, from about 0 (unrelated) to 1 (same meaning). In my test, the matching pairs scored high and unrelated pairs scored low.
- What I could use them for:
searching by meaning instead of exact words
RAG: finding the document chunks most related to a question and giving
them to an LLM, so it answers from real documents instead of guessing

## Practice results
- Sentiment: correct on clear reviews (1.00 confidence). "It's okay, nothing special" was labelled NEGATIVE (0.82), because the model only has POSITIVE and NEGATIVE labels, with no neutral option. The lower score shows less certainty.
Limitation: a model can only give the labels it was trained on.
- Summarisation: I used text-generation with SmolLM2-360M-Instruct.
Its summary: Riya and Arjun discuss the website relaunch check-in, 9 December, and the need for final copy for the pricing page.
Takeaway: small free models run locally and keep data private, but are much less accurate than Claude. Choose based on the task.
- Top similar pairs: 
0.78  The app crashes when I open the camera.  &  Opening the camera makes the app close suddenly.
0.75  Pumpkin prices peak in October.  &  Pumpkins are most expensive in autumn.
0.74  I was charged twice for my subscription.  &  My card was billed two times this month.