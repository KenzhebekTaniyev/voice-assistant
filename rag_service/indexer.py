# rag_service/indexer.py

import os
import logging
from dotenv import load_dotenv

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

from langchain_core.documents import Document

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.info("Indexer started...")

CHUNKS_PATH = os.getenv("CHUNKS_PATH", "/app/docs/chunks")
INDEX_DIR   = os.getenv("INDEX_PATH", "/app/index")  # now a directory
EMBED_MODEL = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")

def index_chunks():
    # Load model
    embed_model = HuggingFaceEmbeddings(model_name=EMBED_MODEL)

    # Collect all chunks as LangChain Documents
    docs = []
    for root, _, files in os.walk(CHUNKS_PATH):
        for fn in sorted(files):
            path = os.path.join(root, fn)
            text = open(path, "r", encoding="utf-8").read()
            docs.append(Document(page_content=text, metadata={"source": path}))

    # Create vectorstore
    vectorstore = FAISS.from_documents(docs, embedding=embed_model)
    vectorstore.save_local(INDEX_DIR)

    print(f"✅ Indexed {len(docs)} chunks → {INDEX_DIR}")

if __name__ == "__main__":
    index_chunks()
