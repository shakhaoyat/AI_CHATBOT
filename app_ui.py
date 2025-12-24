"""Streamlit UI for Smart RAG API."""
import streamlit as st
import requests
import json
import base64
from io import BytesIO
from typing import Optional
import os

# Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Smart RAG - Document Q&A",
    page_icon="🤖",
    layout="wide",
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .result-box {
        padding: 1.5rem;
        border-radius: 0.5rem;
        background-color: #f0f2f6;
        margin: 1rem 0;
    }
    .context-box {
        padding: 1rem;
        border-left: 3px solid #4CAF50;
        background-color: #f9f9f9;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


def get_health():
    """Check API health."""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        return response.json()
    except Exception as e:
        return {"status": "error", "error": str(e)}


def upload_file(file, metadata: Optional[dict] = None):
    """Upload file to API."""
    files = {"file": (file.name, file.getvalue(), file.type)}
    data = {}
    if metadata:
        data["metadata"] = json.dumps(metadata)
    
    try:
        response = requests.post(f"{API_URL}/upload", files=files, data=data, timeout=120)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Upload failed: {str(e)}")
        return None


def query_documents(question: str, file_id: Optional[str] = None, top_k: int = 5, image_base64: Optional[str] = None):
    """Query the document knowledge base."""
    payload = {
        "question": question,
        "top_k": top_k,
    }
    
    if file_id:
        payload["file_id"] = file_id
    
    if image_base64:
        payload["image_base64"] = image_base64
    
    try:
        response = requests.post(f"{API_URL}/query", json=payload, timeout=60)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Query failed: {str(e)}")
        return None


def get_files():
    """Get list of uploaded files."""
    try:
        response = requests.get(f"{API_URL}/files", timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to fetch files: {str(e)}")
        return None


def delete_file(file_id: str):
    """Delete a file."""
    try:
        response = requests.delete(f"{API_URL}/files/{file_id}", timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to delete file: {str(e)}")
        return None


def main():
    """Main Streamlit app."""
    
    # Header
    st.markdown('<div class="main-header">🤖 Smart RAG System</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Multi-Document Question Answering with RAG</div>', unsafe_allow_html=True)
    
    # Check API health
    with st.sidebar:
        st.header("System Status")
        health = get_health()
        
        if health.get("status") == "healthy":
            st.success("✅ API is healthy")
            if "vector_store_stats" in health:
                stats = health["vector_store_stats"]
                st.metric("Total Vectors", stats.get("total_vectors", 0))
                st.metric("Unique Files", stats.get("unique_files", 0))
        else:
            st.error("❌ API is not responding")
            st.stop()
        
        st.divider()
        
        # Settings
        st.header("Settings")
        top_k = st.slider("Results to retrieve", 1, 20, 5)
    
    # Main content tabs
    tab1, tab2, tab3 = st.tabs(["📤 Upload Documents", "💬 Ask Questions", "📁 Manage Files"])
    
    # Tab 1: Upload
    with tab1:
        st.header("Upload Document")
        st.write("Supported formats: PDF, DOCX, TXT, CSV, XLSX, SQLite DB, Images (JPG, PNG)")
        
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=['pdf', 'docx', 'txt', 'csv', 'xlsx', 'db', 'sqlite', 'jpg', 'jpeg', 'png'],
        )
        
        # Optional metadata
        with st.expander("Add Metadata (Optional)"):
            metadata_source = st.text_input("Source")
            metadata_date = st.date_input("Date")
            metadata_tags = st.text_input("Tags (comma-separated)")
        
        if st.button("Upload and Process", type="primary"):
            if uploaded_file:
                with st.spinner("Processing document..."):
                    # Prepare metadata
                    metadata = {}
                    if metadata_source:
                        metadata["source"] = metadata_source
                    if metadata_date:
                        metadata["date"] = str(metadata_date)
                    if metadata_tags:
                        metadata["tags"] = [t.strip() for t in metadata_tags.split(",")]
                    
                    result = upload_file(uploaded_file, metadata if metadata else None)
                    
                    if result:
                        st.success("✅ Document processed successfully!")
                        st.json(result)
            else:
                st.warning("Please select a file first")
    
    # Tab 2: Query
    with tab2:
        st.header("Ask Questions")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            question = st.text_area(
                "Your Question",
                placeholder="e.g., What are the payment terms in the invoice?",
                height=100,
            )
        
        with col2:
            # File filter
            files_data = get_files()
            file_options = {"All Documents": None}
            
            if files_data and files_data.get("files"):
                for file_info in files_data["files"]:
                    file_options[f"{file_info['filename']} ({file_info['file_type']})"] = file_info["file_id"]
            
            selected_file = st.selectbox("Search in", options=list(file_options.keys()))
            file_id = file_options[selected_file]
            
            # Image upload for OCR
            st.write("---")
            image_file = st.file_uploader("Upload Image (Optional)", type=['jpg', 'jpeg', 'png'], key="query_image")
        
        if st.button("Ask Question", type="primary"):
            if question:
                with st.spinner("Searching and generating answer..."):
                    # Encode image if provided
                    image_base64 = None
                    if image_file:
                        image_bytes = image_file.getvalue()
                        image_base64 = base64.b64encode(image_bytes).decode()
                    
                    result = query_documents(question, file_id, top_k, image_base64)
                    
                    if result:
                        # Display answer
                        st.markdown("### 📝 Answer")
                        st.markdown(f'<div class="result-box">{result["answer"]}</div>', unsafe_allow_html=True)
                        
                        # Display metadata
                        metadata = result.get("metadata", {})
                        col1, col2, col3, col4 = st.columns(4)
                        col1.metric("Processing Time", f"{metadata.get('processing_time', 0):.2f}s")
                        col2.metric("Tokens Used", metadata.get('tokens_used', 0))
                        col3.metric("Chunks Retrieved", metadata.get('chunks_retrieved', 0))
                        col4.metric("Model", metadata.get('model', 'N/A'))
                        
                        # Display sources
                        if result.get("context"):
                            st.markdown("### 📚 Sources")
                            for idx, ctx in enumerate(result["context"], 1):
                                with st.expander(f"Source {idx}: {ctx['source']} (Score: {ctx['score']:.3f})"):
                                    st.write(f"**File:** {ctx['source']}")
                                    if ctx.get('page'):
                                        st.write(f"**Page:** {ctx['page']}")
                                    st.write(f"**Relevance Score:** {ctx['score']:.3f}")
                                    st.markdown("**Content:**")
                                    st.text(ctx['text'])
            else:
                st.warning("Please enter a question")
    
    # Tab 3: File Management
    with tab3:
        st.header("Manage Uploaded Files")
        
        files_data = get_files()
        
        if files_data and files_data.get("files"):
            st.write(f"Total files: {files_data['total_files']}")
            
            for file_info in files_data["files"]:
                with st.expander(f"📄 {file_info['filename']}"):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.write(f"**File ID:** {file_info['file_id']}")
                        st.write(f"**Type:** {file_info['file_type']}")
                        st.write(f"**Size:** {file_info['file_size'] / 1024:.2f} KB")
                        st.write(f"**Chunks:** {file_info['chunks_count']}")
                        
                        if file_info.get('custom_metadata'):
                            st.write("**Metadata:**")
                            st.json(file_info['custom_metadata'])
                    
                    with col2:
                        if st.button("Delete", key=f"delete_{file_info['file_id']}", type="secondary"):
                            if st.session_state.get(f"confirm_delete_{file_info['file_id']}"):
                                result = delete_file(file_info['file_id'])
                                if result:
                                    st.success("File deleted!")
                                    st.rerun()
                            else:
                                st.session_state[f"confirm_delete_{file_info['file_id']}"] = True
                                st.warning("Click again to confirm")
        else:
            st.info("No files uploaded yet. Upload some documents in the 'Upload Documents' tab.")


if __name__ == "__main__":
    main()
