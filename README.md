# Local RAG Assistant 🔒

A completely local, privacy-first Retrieval-Augmented Generation (RAG) assistant. It empowers you to converse securely with your personal PDF and text documents strictly on your own hardware without relying on external cloud APIs.

---

## Why Privacy-First?

In the era of cloud-hosted AI, protecting sensitive data is paramount. Traditional cloud LLMs transmit your documentation to third-party servers, posing immediate compliance and security vulnerabilities. This privacy-first RAG pipeline resolves this by performing all embedding calculations and LLM inferences directly on your local hardware.

**Real-world Use Cases:**
1. **Legal & Compliance:** Chat with confidential contracts, NDAs, or court transcripts without violating attorney-client confidentiality or risking data leaks.
2. **Healthcare & HIPAA:** Analyze private patient records, medical histories, and clinical trial results on isolated healthcare networks ensuring full HIPAA compliance.
3. **Proprietary Business Intelligence:** Synthesize corporate strategics, financial spreadsheets, or unreleased HR roadmaps safely securely.
4. **Air-gapped Environments:** Execute intelligent document retrieval in high-security, internet-restricted zones (e.g. government servers, edge defense systems).

---

## Architecture Overview

The assistant orchestrates three specialized layers tightly integrated around **LangChain (LCEL)**:
- **Frontend & Orchestration (`app.py`):** A Streamlit graphical interface executing continuous chat loops with buffered document uploading pipelines.
- **Ingestion & Knowledge Base (`ingest.py`):** LangChain's `PyPDFLoader` imports data, which the `RecursiveCharacterTextSplitter` cuts into meaningful overlapping shards. A CPU-bound HuggingFace pipeline (`all-MiniLM-L6-v2`) mathematically embeds the text, saving it directly to disk into a low-latency `FAISS` vector store.
- **Inference RAG Pipeline (`rag.py`):** Uses an LCEL `Runnable` pipeline tying the precise FAISS semantic search retriever (yielding local chunks) directly into the local **Ollama Mistral 7B** generative language model.

---

## Setup Instructions

### Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com/) installed and running on your host machine.
- Ollama `mistral` model pre-pulled: 
  ```bash
  ollama pull mistral
  ```

### Option 1: Native Installation

1. **Clone and setup a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Set up configurations:**
   Adjust settings (like `CHUNK_SIZE` and `TOP_K`) inside your `.env` file if needed.
4. **Run the Streamlit app:**
   ```bash
   streamlit run app.py
   ```

### Option 2: Docker Installation

Since Ollama usually operates directly on the host machine to easily access hardware acceleration (GPUs), the Docker container runs strictly the Streamlit App and FAISS processing backend.

1. **Edit `.env` for Docker:**
   Inside `.env`, ensure the `OLLAMA_BASE_URL` is configured to target the host machine so the containerized app can reach Ollama.
   ```env
   # Inside .env
   OLLAMA_BASE_URL=http://host.docker.internal:11434
   ```
2. **Build the image:**
   ```bash
   docker build -t local-rag-assistant .
   ```
3. **Run the container:**
   ```bash
   docker run -p 8501:8501 --env-file .env local-rag-assistant
   ```

---

## What I Learned

Throughout the process of engineering this private AI assistant, several strategic technical decisions were solidified:
- **Embracing LangChain Expression Language (LCEL):** While older modular chain wrappers (`RetrievalQA`) are accessible, they suffered extreme fragmentation issues in the latest Python distributions. Transitioning to LangChain Core's LCEL pipelines (`RunnableParallel` & `RunnablePassthrough`) not only secured future package compatibility but fundamentally demystified the data-mapping routing.
- **Dynamic Extrema in Text Chunking:** Settling on an isolated `500 character` chunk length heavily mitigated vector dilution. Smaller datasets mean embedding spaces remain geometrically isolated and hyper-vivid, drastically avoiding "lost in the middle" phenomena. Coupling it with a sliding `50 character` overlap guaranteed coherent contextual bridges across hard split barriers.
- **Granular Control in FAISS:** Writing standard variables to the physical disk inside FAISS enabled persistent application states, eliminating the massive CPU thrashing of embedding massive PDFs every single program reboot. Setting up continuous `FAISS.add_documents()` rather than brute-force recreation drastically accelerated the ingestion UX.
