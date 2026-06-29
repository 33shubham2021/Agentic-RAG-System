from pathlib import Path
import asyncio
import logging
import shutil

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from dotenv import load_dotenv

from app.dto.chroma_db import init_chroma, get_collection, insert_embeddings

load_dotenv()

COLLECTION_NAME = "agenticRAG"

WATCH_DIR = Path("C:/Users/33shu/Documents/Coding/Agentic-RAG-System/RAG_Files/uploads")
PROCESSED_DIR = Path("C:/Users/33shu/Documents/Coding/Agentic-RAG-System/RAG_Files/processed")
FAILED_DIR = Path("C:/Users/33shu/Documents/Coding/Agentic-RAG-System/RAG_Files/failed")


logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("trigger_watcher")

embedding_model = GoogleGenerativeAIEmbeddings()
init_chroma()
vector_store = get_collection(COLLECTION_NAME)


async def process_files():
    files = [f for f in WATCH_DIR.iterdir() if f.is_file()]
 
    if not files:
        return {"message": "No files found.", "results": []}
    
    results = await asyncio.gather(*(handle_file(f) for f in files))
    return {"message": f"Checked {len(files)} file(s).", "results": results}


async def handle_file(path: Path) -> dict:
    try:
        if not await is_file_stable(path):
            return {"file": path.name, "status": "skipped (still being written)"}
 
        await asyncio.to_thread(process_file, path)
 
        destination = PROCESSED_DIR / path.name
        shutil.move(str(path), str(destination))
        return {"file": path.name, "status": "processed", "moved_to": str(destination)}
 
    except Exception as e:
        logger.exception("Failed processing '%s'", path.name)
        try:
            shutil.move(str(path), str(FAILED_DIR / path.name))
        except Exception:
            pass
        return {"file": path.name, "status": "failed", "error": str(e)}
    


async def is_file_stable(path: Path, check_interval: float = 0.3) -> bool:
    """
    Quick safety net: a file's size shouldn't change across a brief
    window if the upload has actually finished. This is a single
    snapshot check -- not the continuous debounce you'd want for slow,
    multi-GB uploads -- but it's enough to dodge grabbing a half-written
    file at the exact instant the endpoint happens to be hit.
    """
    try:
        size_before = path.stat().st_size
    except FileNotFoundError:
        return False
    await asyncio.sleep(check_interval)
    try:
        size_after = path.stat().st_size
    except FileNotFoundError:
        return False
    return size_before == size_after




def process_file(path: Path) -> None:
    """Actual trigger of RAG pipeline"""
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        loader = PyPDFLoader(str(path))
    elif suffix == ".txt":
        loader = TextLoader(str(path), encoding="utf-8")
    else:
        raise ValueError(f"Unsupported file type: {suffix!r}")

    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_documents(docs)

    if not chunks:
        logger.warning("No chunks produced for '%s'", path.name)
        return

    texts = [chunk.page_content for chunk in chunks]
    embeddings = embedding_model.embed_documents(texts)
    ids = [f"{path.stem}_chunk_{i}" for i in range(len(chunks))]
    metadatas = [chunk.metadata for chunk in chunks]

    insert_embeddings(vector_store, ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas)
    logger.info("Processed '%s' → %d chunks inserted", path.name, len(chunks))