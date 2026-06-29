from __future__ import annotations
import chromadb
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.enums.embedding_models import EmbeddingModels

client: chromadb.PersistentClient | None = None
_embedding_model: GoogleGenerativeAIEmbeddings | None = None


def get_embedding_model() -> GoogleGenerativeAIEmbeddings:
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = GoogleGenerativeAIEmbeddings(model=EmbeddingModels.GEMINI_EMBEDDINGS)
    return _embedding_model

def init_chroma():
    global client
    client = chromadb.PersistentClient("./chroma_db")


def get_collection(name: str) -> chromadb.Collection:
    return client.get_or_create_collection(name=name)


def insert_embeddings(collection: chromadb.Collection, ids: list[str],
                      embeddings: list[list[float]], documents: list[str],
                      metadatas: list[dict] | None = None) -> None:
    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas,
    )


def query_embeddings(collection: chromadb.Collection, query_embedding: list[float],
                     n_results: int = 5) -> dict:
    return collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances", "embeddings"],
    )
