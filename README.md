# RAG Tutorials — Local Setup & Usage

This repository is a small Retrieval-Augmented Generation (RAG) demo that lets you upload documents, build a FAISS vector index, and ask natural-language questions using a (configurable) LLM.

This README explains how to run the project locally on your machine (Windows / PowerShell), what the folders mean, and troubleshooting tips.

## What this repo contains

- `app.py` — Streamlit app for uploading documents, building the FAISS index, and asking questions via a simple UI.
- `src/` — core code:
  - `src/data_loader.py` — document loading/parsing
  - `src/embedding.py` — embedding pipeline and chunking
  - `src/vectorstore.py` — FaissVectorStore (build, save, load, query)
  - `src/search.py` — RAGSearch wrapper that combines vectorstore + LLM for a summarizing answer
- `data/` — data folder for PDFs, text files and uploads
  - `data/uploads/` — files saved by the Streamlit UI
- `faiss_store/` — persistent FAISS index (created after ingestion)
  - `faiss_store/faiss.index` and `faiss_store/metadata.pkl`
- `requirements.txt` — Python dependencies used by the project

## Prerequisites

- Python 3.8+ (3.9 or 3.10 recommended)
- PowerShell (Windows) — commands below use PowerShell syntax
- Internet connection (downloading embedding models and sentence-transformers weights)
- (Optional) Groq API key or other LLM provider key, if you want to use the LLM integration

Note: FAISS may be platform-dependent. On Windows you can install `faiss-cpu` via pip (listed in `requirements.txt`), or use a Conda installation for a smoother experience.

## Quick start (Windows / PowerShell)

1. Clone the repository (if not already):

```powershell
git clone <repo-url>
cd "d:\Traditional Rag Impl"
```

2. Create and activate a virtual environment (PowerShell):

```powershell
python -m venv .venv
# Activate the venv in PowerShell
.\.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

4. (Optional) Create a `.env` file at the repository root to store secrets. Example:

```
# .env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.1-8b-instant
```

Note: `src/search.py` currently calls `load_dotenv()` but sets `groq_api_key` inline to an empty string. To use the value from `.env` either edit `src/search.py` to read `os.getenv('GROQ_API_KEY')` or replace the placeholder in the file with your key.

5. Run the Streamlit UI (recommended way to use the app):

```powershell
streamlit run app.py
```

This opens a local browser UI where you can:
- Upload PDF/TXT/DOCX/CSV/JSON/XLSX files (saved to `data/uploads/`)
- Click "Save & Ingest" to build the FAISS index (saved to `faiss_store/`)
- Submit questions and receive summarized answers using the configured LLM

6. Alternatively, run the search script directly (CLI test):

```powershell
python src\search.py
```

This will run the example at the bottom of `src/search.py` which creates a `RAGSearch` instance and performs one example query.

## How ingestion and searching works

- Upload files via Streamlit or drop them into `data/uploads/`.
- The code in `src.data_loader` loads documents and returns them to the vector store.
- `src.vectorstore.FaissVectorStore.build_from_documents` chunks the text, embeds it using `sentence-transformers`, and stores vectors in a FAISS index.
- Index files are saved to `faiss_store/faiss.index` and `faiss_store/metadata.pkl`.
- `src.search.RAGSearch` loads the vector store and queries the top-K similar chunks, then invokes the configured LLM to summarize/answer.

## Data layout (quick)

- `data/uploads/` — place your files here (or use the Streamlit uploader)
- `faiss_store/` — persistent index and metadata (created after first ingestion)

If `faiss_store/faiss.index` and `faiss_store/metadata.pkl` exist, the app will load them instead of rebuilding on every run.

## Troubleshooting & notes

- Faiss installation errors on Windows:
  - If `pip install faiss-cpu` fails, try using Conda:

```powershell
conda create -n rag python=3.10 -y; conda activate rag
conda install -c pytorch faiss-cpu -y
pip install -r requirements.txt
```

  - Or consider using WSL (Windows Subsystem for Linux) for easier Faiss support.

- Large embedding models / CPU usage:
  - `sentence-transformers` will download models to your cache and run on CPU by default. This can take time and memory.
  - Consider smaller embedding models for local runs (the default `all-MiniLM-L6-v2` is small and efficient).

- LLM integration:
  - `src/search.py` uses `langchain_groq.ChatGroq` and expects a Groq API key to be present. If you don't have a Groq key, you can stub out the LLM call or modify `src/search.py` to use a different LLM provider.
  - If you plan to edit `src/search.py`, change the initialization to read the API key from the environment:

```python
import os
from dotenv import load_dotenv
load_dotenv()
# ...
groq_api_key = os.getenv("GROQ_API_KEY", "")
self.llm = ChatGroq(groq_api_key=groq_api_key, model_name=llm_model)
```

- If queries return "No relevant documents found.":
  - Try increasing `top_k` in the UI.
  - Make sure documents were ingested and `faiss_store` contains `faiss.index` and `metadata.pkl`.

## Development notes

- To re-index from scratch, remove the `faiss_store/` directory and re-run ingestion via the Streamlit UI or an ingest script.
- The repo is organized for experimentation; feel free to replace the LLM call with another provider supported by LangChain.

## Example workflow (summary)

1. Activate venv
2. pip install -r requirements.txt
3. streamlit run app.py
4. Upload docs -> Save & Ingest -> Ask questions

## License

This project is licensed under the MIT License - see below for details:

```
MIT License

Copyright (c) 2025 MUkasha09

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

If you'd like, I can also:
- Update `src/search.py` to read the API key from `.env` for convenience,
- Add a small `scripts/` helper to build the index from a folder non-interactively,
- Or add a `README` section with example screenshots or sample queries.

Tell me which follow-up you'd prefer and I will implement it next.