import os
import csv
from datetime import datetime
import gradio as gr
from dotenv import load_dotenv

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.llms import Ollama
from langchain.chains import RetrievalQA, LLMChain
from langchain.prompts import PromptTemplate

from prompts import SYSTEM_PROMPT, QUERY_REWRITE_PROMPT

load_dotenv()

INDEX_DIR = "index"
LOG_FILE = "query_log.csv"

# Ensure log file exists with headers
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(["timestamp", "original_query", "rewritten_query", "answer_preview"])

# ✅ Hugging Face Embeddings (local, free)
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# ✅ Load FAISS index
try:
    vectorstore = FAISS.load_local(INDEX_DIR, embeddings, allow_dangerous_deserialization=True)
except Exception as e:
    raise SystemExit(f"Vector index not found at '{INDEX_DIR}/'. Run 'python ingest.py' first.\nDetails: {e}")

retriever = vectorstore.as_retriever(search_kwargs={"k": int(os.getenv("TOP_K", 5))})

# ✅ Local Ollama LLM (no API calls)
# Make sure you have Ollama installed and a model like llama2 or mistral pulled
# Example: `ollama pull llama2`
llm = Ollama(model="mistral", temperature=0)

# Query rewriting chain
rewrite_prompt = PromptTemplate(input_variables=["query"], template=QUERY_REWRITE_PROMPT)
rewrite_chain = LLMChain(llm=llm, prompt=rewrite_prompt)

# QA prompt
qa_template = f"""{SYSTEM_PROMPT}

Context:
{{context}}

Question: {{question}}

Provide a concise answer and cite sources like (Document, page).
"""
qa_prompt = PromptTemplate(template=qa_template, input_variables=["context", "question"])

# RAG QA chain
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=retriever,
    return_source_documents=True,
    chain_type="stuff",
    chain_type_kwargs={"prompt": qa_prompt}
)

def log_query(original, rewritten, answer):
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            datetime.now().isoformat(timespec="seconds"),
            original,
            rewritten,
            (answer or "")[:300].replace("\n", " ")
        ])

def answer_only(result):
    answer = result.get("result", "")
    sources = result.get("source_documents", [])
    if sources:
        answer += "\n\n**Sources:**\n"
        seen = set()
        for s in sources:
            src = s.metadata.get("source", "Unknown")
            pg = s.metadata.get("page", "?")
            key = (src, pg)
            if key in seen:
                continue
            seen.add(key)
            answer += f"- {src} (Page {pg})\n"
    return answer

def chat_fn(message, history):
    rewritten = rewrite_chain.run(query=message).strip()
    result = qa_chain.invoke({"query": rewritten})
    final_answer = answer_only(result)
    log_query(message, rewritten, final_answer)
    return final_answer

def download_log():
    return LOG_FILE if os.path.exists(LOG_FILE) else None

with gr.Blocks() as demo:
    gr.Markdown("## 📄 Nestle HR Policy Chatbot (Hugging Face + Ollama + LangChain + Gradio)")
    gr.Markdown("Ask questions about HR PDFs. The assistant rewrites your query for better search, retrieves relevant passages, and answers with citations — all locally without internet.")

    chat = gr.ChatInterface(fn=chat_fn, title="Nestle HR Chatbot")

    with gr.Row():
        dl_btn = gr.Button("⬇️ Download Query Log")
        log_file = gr.File(label="query_log.csv", interactive=False)
    dl_btn.click(fn=download_log, inputs=None, outputs=log_file)

if __name__ == "__main__":
    demo.launch()
