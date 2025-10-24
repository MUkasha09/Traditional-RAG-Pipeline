"""Simple Streamlit UI for RAG-Tutorials

Flow:
- User uploads one or more documents
- Files are saved under `data/uploads/`
- `src.data_loader.load_all_documents` loads them
- `src.vectorstore.FaissVectorStore.build_from_documents` creates + saves FAISS index
- `src.search.RAGSearch` is used to answer user queries

Run with:
	streamlit run app.py

"""

import os
from pathlib import Path
from typing import List

import streamlit as st

from src.data_loader import load_all_documents
from src.vectorstore import FaissVectorStore
from src.search import RAGSearch


DATA_UPLOAD_DIR = Path("data/uploads")
os.makedirs(DATA_UPLOAD_DIR, exist_ok=True)


st.set_page_config(page_title="RAG Tutorials — Upload & Query", layout="wide")

st.title("Retrieval Augmentation Generation (RAG) — Upload documents, index, and ask")

st.markdown("Upload PDF / TXT / DOCX / CSV / JSON / XLSX files and build a FAISS index. Then ask a query.")

uploaded_files = st.file_uploader("Upload documents", type=["pdf", "txt", "docx", "csv", "json", "xlsx"], accept_multiple_files=True)

col1, col2 = st.columns([1, 3])

with col1:
	if st.button("Save & Ingest"):
		if not uploaded_files:
			st.warning("No files selected. Please upload files first.")
		else:
			saved_paths: List[Path] = []
			for up in uploaded_files:
				# sanitize filename
				filename = Path(up.name).name
				dest = DATA_UPLOAD_DIR / filename
				with open(dest, "wb") as f:
					f.write(up.getbuffer())
				saved_paths.append(dest)
			st.success(f"Saved {len(saved_paths)} files to {DATA_UPLOAD_DIR}")
			st.info("Loading documents and building FAISS index (this may take a while)...")
			try:
				docs = load_all_documents(str(DATA_UPLOAD_DIR))
				store = FaissVectorStore("faiss_store")
				store.build_from_documents(docs)
				st.success("Index built and saved to faiss_store")
			except Exception as e:
				st.error(f"Ingestion failed: {e}")

with col2:
	st.header("Status & Settings")
	if (DATA_UPLOAD_DIR).exists():
		files = list(DATA_UPLOAD_DIR.glob("**/*"))
		st.write(f"Uploaded files: {len([f for f in files if f.is_file()])}")
		for f in files:
			if f.is_file():
				st.write(f"- {f.name}")
	else:
		st.write("No uploaded files yet.")

st.markdown("---")

st.header("Ask a question")
query = st.text_input("Enter your question")
top_k = st.slider("Top K documents", min_value=1, max_value=10, value=3)

if st.button("Get Answer"):
	if not query:
		st.warning("Please enter a question first.")
	else:
		try:
			# RAGSearch will load existing faiss_store or build if missing
			rag = RAGSearch()
			summary = rag.search_and_summarize(query, top_k=top_k)
			st.subheader("Answer")
			st.write(summary)
		except Exception as e:
			st.error(f"Query failed: {e}")