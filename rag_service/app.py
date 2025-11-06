import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_community.chat_models import ChatOpenAI
from langchain_community.vectorstores import FAISS
# from langchain_openai import OpenAIEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.retrievers.multi_query import MultiQueryRetriever
from langchain.chains import RetrievalQA

# Logging
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Environment config
INDEX_PATH = os.getenv("INDEX_PATH", "/app/index")
META_PATH = os.getenv("META_PATH", "/app/meta.pkl")
DOCS_PATH = os.getenv("PROCESSED_DOCS_PATH", "/app/docs/processed")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4.1-nano")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TOP_K = int(os.getenv("TOP_K", "3"))
EMBED_MODEL = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY not set in environment")

# FastAPI app
app = FastAPI(title="RAG-Fusion Service")

# Request schema
class Query(BaseModel):
    question: str

# Load everything at startup
@app.on_event("startup")
def load_pipeline():
    global retriever, qa_chain
    
    # Load FAISS index with OpenAI Embeddings
    embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)
    # embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
    vectorstore = FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)

    # Multi-query retriever (RAG-Fusion style)
    llm = ChatOpenAI(model=LLM_MODEL, temperature=0, openai_api_key=OPENAI_API_KEY)
    retriever = MultiQueryRetriever.from_llm(retriever=vectorstore.as_retriever(), llm=llm)

    # RetrievalQA chain
    qa_chain = RetrievalQA.from_chain_type(llm=llm, retriever=retriever)
    logger.info("✅ LangChain RAG-Fusion pipeline initialized")

@app.post("/query")
def ask_rag(q: Query):
    try:
        answer = qa_chain.run(q.question)
        return {"answer": answer}
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        raise HTTPException(status_code=500, detail=f"LangChain error: {e}")
