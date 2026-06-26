"""
Building RAG Pipelines
Complete retrieval-augmented generation implementation
"""

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import OpenAIEmbeddings
from langchain.chat_models import init_chat_model
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from dotenv import load_dotenv
import os
import hashlib

load_dotenv()

embeddings_model = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

# Creating my own custom knowledge base
KNOWLEDGE_BASE = """# LangChain Framework

LangChain is a framework for developing applications powered by language models. It was created by Harrison Chase in October 2022.

## Core Components

1. **Models**: LangChain supports various LLM providers including OpenAI, Anthropic, and local models.

2. **Prompts**: Templates for structuring inputs to language models.

3. **Chains**: Sequences of calls to models and other components.

4. **Agents**: Systems that use LLMs to determine which actions to take.

5. **Memory**: Components for persisting state between chain/agent calls.

## LangGraph

LangGraph is a library for building stateful, multi-actor applications. Key features:
- State management
- Cycles and loops
- Human-in-the-loop
- Persistence

## Pricing

LangChain itself is open source and free. LangSmith (the observability platform) has a free tier and paid plans starting at $39/month.

## Getting Started

Install with: pip install langchain langchain-openai
Create your first chain in under 10 lines of code.
"""

llm =  init_chat_model(
    model="gemini-2.5-flash",
    model_provider="google_genai",
    temperature=0.2
)


def create_kb():
    chroma_path = os.getenv("CHROMA_DB_PATH")

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    doc = Document(
        page_content=KNOWLEDGE_BASE, metadata={"source": "langchain_knowledge_base.md"}
    )
    chunks = splitter.split_documents([doc])

    # Deterministic ID per chunk based on content hash
    chunk_ids = [hashlib.md5(chunk.page_content.encode()).hexdigest() for chunk in chunks]

    vector_store = Chroma(persist_directory=chroma_path, embedding_function=embeddings_model)

    existing_ids = set(vector_store.get(ids=chunk_ids)["ids"])
    new_chunks = [(chunk, cid) for chunk, cid in zip(chunks, chunk_ids) if cid not in existing_ids]

    if new_chunks:
        new_docs, new_ids = zip(*new_chunks)
        vector_store.add_documents(documents=list(new_docs), ids=list(new_ids))
        print(f"Inserted {len(new_docs)} new chunk(s).")
    else:
        print("All chunks already present in DB, skipping ingestion.")

    return vector_store


def demo_basic_rag():

    vector_store = create_kb()
    retriever = vector_store.as_retriever(
        search_type="similarity", search_kwargs={"k": 2}
    )

    prompt = ChatPromptTemplate.from_template(
        """
Answer the question based only on the following context:

{context}

Question: {question}

Answer:


Make sure to answer in a concise manner,
and if you don't know the answer, just say "I don't know."""
    )

    def format_docs(docs):
        return "\n\n".join([doc.page_content for doc in docs])

    rag_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    questions = [
        "What is LangChain?",
        "Who created LangChain?",
        "What is LangGraph used for?",
        "Who is the incharge of the PMO office of India"
    ]

    print("Basic RAG Demo:\n")
    for q in questions:
        answer = rag_chain.invoke(q)
        print(f"Q: {q}")
        print(f"A: {answer}\n")


if __name__ == "__main__":
    demo_basic_rag()
