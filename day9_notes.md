# Day 9: RAG
- What RAG is: 
Retrieval-Augmented Generation means the app first finds the parts of my own documents that are most related to a question, then gives those parts to the LLM along with the question. The LLM answers from my documents instead of from its memory, so it can use private or recent information and is much less likely to make things up.
- The 4 steps: 
Knowledge base: split the documents into chunks, turn each chunk into an embedding, and store them in a vector database (Chroma).
Question: the user asks something.
Retrieval: turn the question into an embedding and find the 3 closest chunks (lowest distance).
Generation: put those chunks into the prompt with rules and send it to Claude.
- Chunking / vector database / keyword vs vector vs hybrid search:
Chunking: splitting documents into small pieces which is needed because LLMs have token limits, smaller prompts cost less, and small chunks let retrieval find exactly the relevant part.
Vector database: stores embeddings and quickly finds the closest ones to a question. I have used Chroma
Keyword search: matches exact words but misses different wording.
Vector search: matches meaning using embeddings but can miss exact terms like codes or names.
Hybrid search: combines both to get the benefits of each.
- My results (5 test questions):  
All 5 correct, each with the right source file.
- What could go wrong: 
Wrong chunk retrieved: if the question is worded very differently, or two documents sound similar, the top 3 may miss the right chunk, and the answer will be wrong or "not found" even though the information exists.
Answer not in the docs: without the "say if it's not there" rule, the LLM might fill the gap from memory and make something up.
Chunks too small: a chunk can lose its context or the answer gets split across chunks.
Chunks too big: chunks contain lots of unrelated text, which makes retrieval less precise and prompts longer and more expensive.
Outdated documents: RAG is only as accurate as the documents it's given.
