import os
from dotenv import load_dotenv
import anthropic
import chromadb
from sentence_transformers import SentenceTransformer
import gradio as gr

# Setup 
load_dotenv()
client = anthropic.Anthropic()
embedder = SentenceTransformer("all-MiniLM-L6-v2")
DOCS_FOLDER = "rag_docs"

# 1. Knowledge base: load, chunk, embed, store 
chunks = []
for filename in os.listdir(DOCS_FOLDER):
    if filename.endswith(".txt"):
        with open(os.path.join(DOCS_FOLDER, filename), encoding="utf-8") as f:
            for line in f.read().split("\n"):
                if line.strip():
                    chunks.append({"source": filename, "text": line.strip()})

texts = [c["text"] for c in chunks]
db = chromadb.Client()
collection = db.get_or_create_collection("policies")
collection.add(
    ids=[f"chunk{i}" for i in range(len(chunks))],
    documents=texts,
    embeddings=embedder.encode(texts).tolist(),
    metadatas=[{"source": c["source"]} for c in chunks],
)
print(f"Loaded {len(chunks)} chunks from {DOCS_FOLDER}")

# 2-4. Question, retrieval, generation 
def get_text(message):
    return "".join(b.text for b in message.content if b.type == "text")

def ask(question):
    if not question.strip():
        return "Please type a question.", ""

    res = collection.query(
        query_embeddings=[embedder.encode(question).tolist()], n_results=3
    )
    context = "\n".join(
        f"[{meta['source']}] {text}"
        for text, meta in zip(res["documents"][0], res["metadatas"][0])
    )

    prompt = f"""Answer the question using only the policy extracts below.
After the answer, write "Source:" and the file name(s) you used.
If the extracts don't contain the answer, say "I couldn't find this in the documents."
If the answer follows directly from the extracts, state it and explain which rule it comes from.

Extracts:
{context}

Question: {question}"""

    msg = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}],
    )
    return get_text(msg), context

# Web interface
demo = gr.Interface(
    fn=ask,
    inputs=gr.Textbox(label="Your question", placeholder="How many sick days do I get?"),
    outputs=[
        gr.Textbox(label="Answer", lines=6),
        gr.Textbox(label="Retrieved extracts", lines=6),
    ],
    title="Company policy assistant",
    description="Ask a question about leave, travel or remote work. Answers come only from the policy documents and name their source.",
    examples=["How many days of sick leave do I get?", "What is the dress code?"],
)

if __name__ == "__main__":
    demo.launch()