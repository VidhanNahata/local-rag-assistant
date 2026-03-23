# 2-Minute Demo Script: Local RAG Assistant

**Goal:** Showcase how a user can effortlessly query completely private, isolated documents natively on their hardware without any data leaks.
**Tone:** Professional, clear, and reassuring.

---

### [0:00 - 0:20] Introduction & Value Proposition
**VISUAL:**
- Screen recording starts on the blank Streamlit interface (Chat section reading: "👋 Welcome! No documents...").
- Camera zooms briefly into the "Local RAG Setup" sidebar.

**AUDIO (Voiceover):**
> "Hi, today I'll show you how to chat with your sensitive, confidential documents without ever sending your data across the internet. This is a 100% offline, privacy-first Retrieval-Augmented Generation assistant powered entirely by your local hardware using Ollama and LangChain."

### [0:20 - 0:45] The Setup & Ingestion Pipeline
**VISUAL:**
- Presenter drags and drops a sample PDF (e.g., `Employee_Handbook_2026.pdf`) into the sidebar uploader.
- Clicks **"Ingest Documents"**.
- A loading spinner flashes. A green success box pops up indicating ingestion completion.

**AUDIO (Voiceover):**
> "On the left side, we simply drag-and-drop our proprietary files—like this PDF employee handbook—and click ingest. Under the hood, the system slices the document into highly specific 500-character chunks, converts them into mathematical vectors using a lightweight CPU text embedding model, and saves them to a permanent local FAISS array. No cloud APIs, no expensive usage fees."

### [0:45 - 1:25] The Query & Response
**VISUAL:**
- Presenter types in the chat box: *"What is the standard policy regarding remote work location boundaries across international borders?"*
- Hits enter. Takes a few seconds showing the word "Thinking..." spinning.
- The assistant types out a concise, accurate response based strictly on the uploaded handbook.

**AUDIO (Voiceover):**
> "Let's ask the assistant a complex policy question based on the document. Because the LLM we're using—Mistral 7B—is executing locally on our machine, it queries our database via semantic search to fetch the four most historically relevant chunks, analyzes them, and crafts this perfectly accurate response strictly constrained by our provided context."

### [1:25 - 1:50] Transparency & Source Checking
**VISUAL:**
- Presenter clicks the grey **"View Sources (X chunks used)"** dropdown beneath the generated response.
- Exposes visually distinct block elements highlighting `Employee_Handbook_2026.pdf`, the exact page number `(Page 14)`, and the text snippet referencing the quoted location policy.

**AUDIO (Voiceover):**
> "But how do we trust it? By eliminating hallucinations. After every single response, our system transparently reveals the exact source documents, the page numbers, and the text snippets it used to derive its answer. You can audit its logic with a single click."

### [1:50 - 2:00] Conclusion & Call to Action
**VISUAL:**
- Zoom out. Presenter clicks the "Clear Knowledge Base" button, resetting the UI fully.
- Fade to black with a GitHub link/logo on the screen.

**AUDIO (Voiceover):**
> "Total privacy. Complete transparency. Zero inference costs. Check out the GitHub repository below to deploy this Local RAG architecture yourself."
