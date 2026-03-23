"""
create_sample_files.py — Create sample PDF and TXT for testing ingest.py
"""

from fpdf import FPDF
import os

docs_dir = os.path.join(os.path.dirname(__file__), "docs")
os.makedirs(docs_dir, exist_ok=True)

# ── Sample TXT ──
txt_content = """Artificial Intelligence and Machine Learning

Artificial intelligence (AI) refers to the simulation of human intelligence in machines
that are programmed to think and learn like humans. The term may also be applied to any
machine that exhibits traits associated with a human mind such as learning and
problem-solving.

Machine learning is a subset of artificial intelligence that provides systems the ability
to automatically learn and improve from experience without being explicitly programmed.
Machine learning focuses on the development of computer programs that can access data and
use it to learn for themselves.

Deep learning is a subset of machine learning that uses neural networks with many layers.
These deep neural networks attempt to simulate the behavior of the human brain, allowing
them to learn from large amounts of data. While a neural network with a single layer can
still make approximate predictions, additional hidden layers can help to optimize and
refine for accuracy.

Natural Language Processing (NLP) is a branch of AI that helps computers understand,
interpret, and manipulate human language. NLP draws from many disciplines, including
computer science and computational linguistics, in its pursuit to fill the gap between
human communication and computer understanding.

Reinforcement learning is an area of machine learning concerned with how intelligent
agents ought to take actions in an environment in order to maximize the notion of
cumulative reward. Reinforcement learning differs from supervised learning in not needing
labelled input/output pairs to be presented, and in not needing sub-optimal actions to be
explicitly corrected.
"""

txt_path = os.path.join(docs_dir, "sample.txt")
with open(txt_path, "w", encoding="utf-8") as f:
    f.write(txt_content)
print(f"✓ Created: {txt_path}")


# ── Sample PDF (using fpdf2) ──
try:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Page 1
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Introduction to RAG Systems", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    pdf.set_font("Helvetica", "", 11)
    page1_text = (
        "Retrieval-Augmented Generation (RAG) is a technique that combines the strengths "
        "of retrieval-based and generative AI models. Instead of relying solely on a "
        "language model's internal knowledge, RAG first retrieves relevant documents from "
        "a knowledge base, then feeds them as context to the language model to generate "
        "more accurate and grounded responses.\n\n"
        "The key components of a RAG system are:\n\n"
        "1. Document Ingestion: Loading documents from various sources (PDFs, text files, "
        "web pages) and splitting them into manageable chunks.\n\n"
        "2. Embedding: Converting text chunks into numerical vectors using embedding models "
        "like sentence-transformers.\n\n"
        "3. Vector Store: Storing these embeddings in a vector database (like FAISS) that "
        "supports efficient similarity search.\n\n"
        "4. Retrieval: When a user asks a question, the system converts the query into an "
        "embedding and finds the most similar chunks in the vector store.\n\n"
        "5. Generation: The retrieved chunks are passed as context to a language model "
        "(like Mistral 7B via Ollama) which generates a natural language answer."
    )
    pdf.multi_cell(0, 6, page1_text)

    # Page 2
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "Why Local RAG?", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.set_font("Helvetica", "", 11)
    page2_text = (
        "Running a RAG system locally offers several advantages:\n\n"
        "Privacy: Your documents never leave your machine. This is critical for sensitive "
        "data like medical records, legal documents, or proprietary business information.\n\n"
        "Cost: No API fees. Once the model is downloaded, inference is free.\n\n"
        "Offline Access: Works without an internet connection after initial setup.\n\n"
        "Customization: Full control over the model, chunking strategy, retrieval "
        "parameters, and prompt templates.\n\n"
        "Tools like Ollama make it easy to run powerful open-source models (Mistral, "
        "Llama, Phi) locally on consumer hardware. Combined with LangChain for "
        "orchestration and FAISS for vector search, you can build a production-quality "
        "RAG system entirely on your laptop."
    )
    pdf.multi_cell(0, 6, page2_text)

    pdf_path = os.path.join(docs_dir, "sample.pdf")
    pdf.output(pdf_path)
    print(f"✓ Created: {pdf_path}")

except ImportError:
    print("  ⚠ fpdf2 not installed. Install with: pip install fpdf2")
    print("  Skipping PDF creation. You can still test with sample.txt.")
