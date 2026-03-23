"""
ingest.py — Document Ingestion & Vector Storage Module
======================================================
Loads documents, chunks them, computes embeddings, and stores in FAISS.
"""

import sys
import os
import shutil
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings


# ── Configuration ──────────────────────────────────────────────
load_dotenv()

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 500))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 50))
VECTOR_STORE_PATH = os.getenv("VECTOR_STORE_PATH", "vectorstore")
EMBED_MODEL = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")


def get_embeddings():
    """Returns the HuggingFace embeddings model configured for CPU."""
    return HuggingFaceEmbeddings(
        model_name=EMBED_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


def load_documents(file_paths: list[str]):
    """Loads PDF and TXT files."""
    documents = []
    for path in file_paths:
        if not os.path.exists(path):
            print(f"  ⚠ Skipping (file not found): {path}")
            continue

        ext = os.path.splitext(path)[1].lower()
        if ext == ".pdf":
            loader = PyPDFLoader(path)
            docs = loader.load()
            print(f"  ✓ Loaded PDF : {path}  ({len(docs)} pages)")
        elif ext == ".txt":
            loader = TextLoader(path, encoding="utf-8")
            docs = loader.load()
            print(f"  ✓ Loaded TXT : {path}  ({len(docs)} document)")
        else:
            print(f"  ⚠ Skipping (unsupported format): {path}")
            continue
        documents.extend(docs)
    return documents


def split_documents(documents):
    """Splits documents into smaller chunks."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(documents)


def ingest(file_paths: list[str]):
    """Full pipeline: Load → Split → Embed → Store."""
    print("=" * 60)
    print("  Document Ingestion & Embedding Pipeline")
    print("=" * 60)

    # 1. Load
    print(f"\n[1/3] Loading {len(file_paths)} file(s)...")
    documents = load_documents(file_paths)
    if not documents:
        print("\n  ✗ No documents were loaded. Exiting.")
        return None

    # 2. Split
    print(f"\n[2/3] Splitting into chunks (size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})...")
    chunks = split_documents(documents)
    print(f"  ✓ Created {len(chunks)} chunks.")

    # 3. Embed & Store
    print(f"\n[3/3] Generating embeddings and updating vector store '{VECTOR_STORE_PATH}'...")
    embeddings = get_embeddings()

    # If vector store already exists, ADD new docs to it. Otherwise create it.
    index_path = os.path.join(VECTOR_STORE_PATH, "index.faiss")
    if os.path.exists(index_path):
        print(f"  → Found existing vector store. Adding new chunks...")
        store = FAISS.load_local(
            VECTOR_STORE_PATH, 
            embeddings, 
            allow_dangerous_deserialization=True
        )
        store.add_documents(chunks)
    else:
        print(f"  → Creating new vector store...")
        store = FAISS.from_documents(chunks, embeddings)

    # Save to disk
    store.save_local(VECTOR_STORE_PATH)
    print(f"  ✓ Vector store saved to disk successfully.\n")

    return store


def load_store():
    """Loads the persisted vector store from disk."""
    index_path = os.path.join(VECTOR_STORE_PATH, "index.faiss")
    if not os.path.exists(index_path):
        print(f"Warning: Vector store '{VECTOR_STORE_PATH}' does not exist.")
        return None
    
    embeddings = get_embeddings()
    return FAISS.load_local(
        VECTOR_STORE_PATH, 
        embeddings, 
        allow_dangerous_deserialization=True
    )


def clear_store():
    """Deletes the vector store from disk."""
    if os.path.exists(VECTOR_STORE_PATH):
        shutil.rmtree(VECTOR_STORE_PATH)
        print(f"✓ Vector store '{VECTOR_STORE_PATH}' has been deleted.")
    else:
        print(f"⚠ Vector store '{VECTOR_STORE_PATH}' not found. Nothing to delete.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ingest.py <file1.pdf> <file2.txt> ...")
        sys.exit(1)

    file_paths = sys.argv[1:]
    ingest(file_paths)