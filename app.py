"""
app.py — Streamlit UI for Local RAG Assistant
"""

import os
import tempfile
import streamlit as st
from ingest import ingest, load_store, clear_store
from rag import build_rag_chain, query

# ── Page Configuration ─────────────────────────────────────────
st.set_page_config(
    page_title="Local RAG Assistant",
    page_icon="🤖",
    layout="wide"
)

# ── Sidebar ────────────────────────────────────────────────────
with st.sidebar:
    st.title("🤖 Local RAG Setup")
    
    st.markdown("### 1. Upload Documents")
    uploaded_files = st.file_uploader(
        "Upload PDF or TXT files", 
        type=["pdf", "txt"], 
        accept_multiple_files=True
    )
    
    if st.button("Ingest Documents"):
        if uploaded_files:
            with st.spinner("Chunking and generating embeddings..."):
                # Save uploaded files to a temporary directory before ingesting
                temp_dir = tempfile.mkdtemp()
                file_paths = []
                for uploaded_file in uploaded_files:
                    # Persist filename & extension so loaders can infer type dynamically
                    file_path = os.path.join(temp_dir, uploaded_file.name)
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    file_paths.append(file_path)
                
                # Execute backend ingestion pipeline
                ingest(file_paths)
                
                # Invalidate the cached chain so it reloads the freshly built vector store
                st.cache_resource.clear()
                
            st.success(f"Successfully ingested {len(uploaded_files)} file(s)!")
        else:
            st.warning("Please upload files first.")
            
    st.markdown("---")
    st.markdown("### 2. Manage Database")
    if st.button("Clear Knowledge Base"):
        # Clear Streamlit cache and force garbage collection to release file locks
        st.cache_resource.clear()
        import gc
        gc.collect()
        
        try:
            clear_store()
            if "messages" in st.session_state:
                st.session_state.messages = []
            st.success("Knowledge base cleared.")
        except PermissionError:
            st.error("Could not clear knowledge base due to file locks. Please restart the app.")
        

    st.markdown("---")
    st.markdown("### Model Information")
    st.caption("**LLM:** Ollama (mistral 7B)")
    st.caption("**Embeddings:** all-MiniLM-L6-v2 (CPU)")
    st.caption("**Vector Store:** FAISS")


# ── RAG Chain Initialization ───────────────────────────────────
@st.cache_resource(show_spinner="Loading knowledge base and RAG chain...")
def get_rag_chain():
    """
    Loads the persistent FAISS store and seamlessly binds it to the LCEL chain.
    Cached so it doesn't arbitrarily reload the model/index during re-renders.
    """
    store = load_store()
    if store is None:
        return None
    return build_rag_chain(store)

chain = get_rag_chain()


# ── Main Chat Interface ────────────────────────────────────────
st.title("Chat with your Documents")

# Guardrail: Blank State
if chain is None:
    st.info("👋 Welcome! No documents have been ingested yet. Please upload PDF or TXT files in the sidebar and click **Ingest Documents** to get started.")
else:
    # Initialize message history
    if "messages" not in st.session_state:
        st.session_state.messages = []
        
    # Render chat messages from history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Conditionally render expandable sources for assistant messages
            if message["role"] == "assistant" and "sources" in message:
                with st.expander(f"View Sources ({len(message['sources'])} chunks used)"):
                    for idx, source in enumerate(message["sources"], 1):
                        # Extract clean filename from OS path string
                        filename = source["source"].split("/")[-1].split("\\")[-1]
                        st.markdown(f"**{idx}. {filename}** (Page {source['page']})")
                        st.caption(f"_{source['snippet']}_")
                        
    # Accept and process new user input
    if prompt := st.chat_input("Ask a question about your documents..."):
        # Instantly render the user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
            
        # Process context and generate assistant response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = query(chain, prompt)
                answer = response["answer"]
                sources = response["sources"]
                
                # Render the answer streaming down
                st.markdown(answer)
                
                # Render the structured sources strictly below the answer natively
                if sources:
                    with st.expander(f"View Sources ({len(sources)} chunks used)"):
                        for idx, source in enumerate(sources, 1):
                            filename = source["source"].split("/")[-1].split("\\")[-1]
                            st.markdown(f"**{idx}. {filename}** (Page {source['page']})")
                            st.caption(f"_{source['snippet']}_")
                            
        # Persist response object inside chat history
        st.session_state.messages.append({
            "role": "assistant", 
            "content": answer,
            "sources": sources
        })