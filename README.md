# Nestlé HR RAG Chatbot (LangChain + Gradio)

A conversational chatbot that answers questions about Nestlé HR PDFs using a Retrieval-Augmented Generation (RAG) pipeline built with **LangChain**, **OpenAI**, **FAISS**, and **Gradio**.

## ⭐ STAR Summary
- **Situation:** HR teams spend time searching lengthy reports/policies.
- **Task:** Provide a chatbot that answers questions grounded in PDFs.
- **Action:** PDF → chunk → embed → FAISS → retrieve → GPT answer with citations; query rewriting + logging; Gradio UI.
- **Result:** Faster answers, consistent interpretations, and a shareable web UI with auditable sources.

---

## 📁 Project Structure
```
nestle-hr-rag-langchain/
├─ app.py           # Gradio chatbot (query rewrite + logging + download log)
├─ ingest.py        # Build FAISS index from PDFs
├─ prompts.py       # System & rewrite prompts
├─ requirements.txt
├─ .env.example
├─ data/            # Put HR PDFs here
├─ index/           # Generated FAISS index
└─ query_log.csv    # (auto-created at runtime)
```

## 🚀 Quickstart

1. **Install**
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

2. **Configure**
```bash
cp .env.example .env
# edit .env with your OPENAI_API_KEY
```

3. **Add PDFs**
Place Nestlé HR PDFs in the `data/` folder.

4. **Build the index**
```bash
python ingest.py
```

5. **Run the app**
```bash
python app.py
```

Open the URL printed by Gradio to use the chatbot.

---

## 🧠 How it works

1. **Ingestion** (`ingest.py`): Loads PDFs with `PyPDFLoader`, splits with `RecursiveCharacterTextSplitter`, embeds via `OpenAIEmbeddings`, and stores in FAISS.
2. **Query Rewriting** (`app.py`): Uses an LLM chain to rewrite ambiguous user questions into precise retrieval queries.
3. **Retrieval + Answer**: Retrieves top-k chunks from FAISS and prompts the LLM with context. Answers cite (Document, page).
4. **Logging**: Each turn logs timestamp, original query, rewritten query, and an answer preview to `query_log.csv`.
5. **UI**: Gradio chat interface with a **Download Query Log** button for instant analytics export.

---

## 🔐 Notes & Guardrails
- The assistant only answers from provided documents; otherwise it says it doesn't know.
- Avoid sharing PII; tailor PDFs to contain only compliant HR material.
- Tune `.env` values for chunking and `TOP_K` retrieval depth.

---

## 📦 Deployment
- **Gradio Share:** `demo.launch(share=True)` inside `app.py` (for quick demos).
- **Docker (optional):**
  ```dockerfile
  FROM python:3.11-slim
  WORKDIR /app
  COPY . .
  RUN pip install -r requirements.txt
  ENV PORT=7860 HOST=0.0.0.0
  EXPOSE 7860
  CMD ["python", "app.py"]
  ```

---

## ✅ Checklist for LMS submission
- [x] Implemented LangChain-based ingestion, retrieval, and QA.
- [x] Integrated query rewriting and source citations.
- [x] Built a Gradio chatbot UI.
- [x] Added logging + a download button for the log.
- [x] Included STAR narrative and documentation.
