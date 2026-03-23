"""
rag.py — RAG Query Engine using LangChain (LCEL) and local Ollama (Mistral).
"""

from langchain_community.vectorstores import FAISS
from langchain_community.llms import Ollama
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough, RunnableParallel
from langchain_core.output_parsers import StrOutputParser
import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
TOP_K = int(os.getenv("TOP_K", 4))

PROMPT_TEMPLATE = """You are a helpful assistant that answers questions strictly 
based on the provided context. If the answer is not in the context, say 
"I couldn't find that in the uploaded documents." Do not make up information.

Context:
{context}

Question: {question}

Answer:"""


def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)


def build_rag_chain(store: FAISS):
    """
    Builds the LCEL RAG chain combining the FAISS retriever and Ollama LLM.
    """
    llm = Ollama(
        model=OLLAMA_MODEL, 
        base_url=OLLAMA_BASE_URL,
        temperature=0.1
    )
    
    prompt = PromptTemplate.from_template(PROMPT_TEMPLATE)
    
    retriever = store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": TOP_K}
    )
    
    # LCEL Pipeline:
    # 1. Fetch relevant documents (context) & pass through the question
    # 2. Format documents into a single string
    # 3. Feed context string + question into the Prompt Template
    # 4. Run Ollama LLM
    # 5. Parse string output
    
    rag_chain_with_source = (
        RunnableParallel({
            "context": retriever,
            "question": RunnablePassthrough()
        })
        .assign(
            answer=(
                RunnablePassthrough()
                | (lambda x: {"context": format_docs(x["context"]), "question": x["question"]})
                | prompt
                | llm
                | StrOutputParser()
            )
        )
    )
    
    return rag_chain_with_source


def query(chain, question: str) -> dict:
    """
    Queries the RAG chain and formats the response with the answer and sources.
    """
    # invoke takes the raw question string because of RunnablePassthrough()
    result = chain.invoke(question)
    
    answer = result.get("answer", "")
    source_documents = result.get("context", [])
    
    sources = []
    for doc in source_documents:
        meta = doc.metadata
        # Replace newlines in snippet to make console output readable
        snippet = doc.page_content.strip().replace("\n", " ")[:200]
        
        sources.append({
            "source": meta.get("source", "Unknown Source"),
            "page": meta.get("page", "N/A"),
            "snippet": f"{snippet}..."
        })
        
    return {
        "answer": answer.strip(),
        "sources": sources
    }


# ── CLI Testing ────────────────────────────────────────────────
if __name__ == "__main__":
    from ingest import load_store
    
    print("Loading vector store...")
    store = load_store()
    if not store:
        print("✗ No vector store found. Please run ingest.py first.")
        exit(1)
        
    print(f"Building LCEL RAG chain with {OLLAMA_MODEL}...")
    chain = build_rag_chain(store)
    
    q = "What is a RAG system? Explain its key components."
    print("=" * 60)
    print(f"Question: {q}")
    print("=" * 60)
    print("Thinking...")
    
    res = query(chain, q)
    
    print("\n[ Answer ]")
    print(res["answer"])
    
    print("\n[ Sources ]")
    for idx, s in enumerate(res["sources"], 1):
        filename = s["source"].split("\\")[-1].split("/")[-1]
        print(f"  {idx}. {filename} (Page: {s['page']})")
        print(f"     Snippet: \"{s['snippet']}\"\n")