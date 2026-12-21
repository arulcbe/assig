import os
import tempfile
import streamlit as st
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

st.set_page_config(page_title="Multi-PDF RAG", page_icon="📚", layout="wide")
st.title("📚 Multi-PDF RAG App")

# Check API Key from environment variable
if not os.getenv("OPENAI_API_KEY"):
  st.error(
      "Missing `OPENAI_API_KEY` environment variable. Set it in your terminal"
      " and restart Streamlit."
  )
  st.stop()

# Initialize session state
if "vector_store" not in st.session_state:
  st.session_state.vector_store = None
if "chunk_count" not in st.session_state:
  st.session_state.chunk_count = 0
if "indexed_files" not in st.session_state:
  st.session_state.indexed_files = []


def build_vector_store(uploaded_files, chunk_size=1000, chunk_overlap=200):
  """Load multiple PDFs, preserve filename/page metadata, chunk, and embed into FAISS."""
  all_docs = []

  for uploaded_file in uploaded_files:
    # PyPDFLoader requires a file path on disk, so write to a temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
      tmp_file.write(uploaded_file.getvalue())
      tmp_path = tmp_file.name

    try:
      loader = PyPDFLoader(tmp_path)
      pages = loader.load()

      # Overwrite temp path metadata with the real uploaded filename
      for page in pages:
        page.metadata["source"] = uploaded_file.name
        # PyPDFLoader page numbers are 0-indexed; convert to 1-indexed for humans
        page.metadata["page_display"] = page.metadata.get("page", 0) + 1

      all_docs.extend(pages)
    finally:
      os.remove(tmp_path)

  # Split text into overlapping chunks
  splitter = RecursiveCharacterTextSplitter(
      chunk_size=chunk_size, chunk_overlap=chunk_overlap
  )
  chunks = splitter.split_documents(all_docs)

  # Embed and build a single FAISS vector store
  embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
  vector_store = FAISS.from_documents(chunks, embeddings)

  return vector_store, len(chunks)


def format_docs(docs):
  """Format retrieved chunks with explicit source tags so the LLM knows where each fact came from."""
  formatted = []
  for i, doc in enumerate(docs, start=1):
    source = doc.metadata.get("source", "Unknown file")
    page = doc.metadata.get("page_display", "?")
    formatted.append(
        f"[Excerpt {i} | File: {source}, Page: {page}]\n{doc.page_content}"
    )
  return "\n\n---\n\n".join(formatted)


# Sidebar: Upload & Index
with st.sidebar:
  st.header("1. Upload PDFs")
  uploaded_files = st.file_uploader(
      "Choose one or more PDF files",
      type=["pdf"],
      accept_multiple_files=True,
  )

  # Tuning controls to experiment with chunking & retrieval
  with st.expander("Chunking Settings"):
    chunk_size = st.number_input(
        "Chunk size (chars)", min_value=200, max_value=3000, value=1000, step=100
    )
    chunk_overlap = st.number_input(
        "Chunk overlap (chars)", min_value=0, max_value=500, value=200, step=50
    )
    top_k = st.slider("Chunks to retrieve (k)", min_value=1, max_value=10, value=4)

  if st.button("Build Vector Database", disabled=not uploaded_files):
    with st.spinner("Reading, chunking, and embedding PDFs..."):
      store, count = build_vector_store(uploaded_files, chunk_size, chunk_overlap)
      st.session_state.vector_store = store
      st.session_state.chunk_count = count
      st.session_state.indexed_files = [f.name for f in uploaded_files]

  if st.session_state.vector_store:
    st.success(f"Indexed **{st.session_state.chunk_count} chunks** across {len(st.session_state.indexed_files)} file(s).")
    st.caption("Files: " + ", ".join(st.session_state.indexed_files))

# Main Area: Ask Questions
st.header("2. Ask Questions Across Your Documents")
question = st.text_input("Enter your question:")

if question:
  if not st.session_state.vector_store:
    st.warning("Please upload PDFs and click **Build Vector Database** first.")
  else:
    retriever = st.session_state.vector_store.as_retriever(
        search_kwargs={"k": top_k}
    )

    # Prompt explicitly instructs the LLM to surface contradictions and cite inline
    prompt = ChatPromptTemplate.from_template(
        """You are a precise research assistant answering questions from multiple PDF documents.

Use ONLY the provided context excerpts below. Follow these rules strictly:
1. Cite the source file name and page number inline for every fact (e.g., `[file.pdf, p. 3]`).
2. If different documents or excerpts DISAGREE or give conflicting information, DO NOT quietly pick one—explicitly state the disagreement and cite both sources.
3. If the context does not contain the answer, say "I could not find this in the uploaded documents."

Context:
{context}

Question: {question}

Answer:"""
    )

    model = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    chain = prompt | model | StrOutputParser()

    with st.spinner("Searching documents and generating answer..."):
      docs = retriever.invoke(question)
      answer = chain.invoke({
          "context": format_docs(docs),
          "question": question,
      })

    st.subheader("Answer")
    st.markdown(answer.replace("$", r"\$"))


    st.subheader("Sources Used")
    # Deduplicate (file, page) pairs for a clean summary list
    seen_sources = set()
    for doc in docs:
      src = doc.metadata.get("source", "Unknown file")
      pg = doc.metadata.get("page_display", "?")
      if (src, pg) not in seen_sources:
        seen_sources.add((src, pg))
        with st.expander(f"📄 {src} — Page {pg}"):
          st.write(doc.page_content)
