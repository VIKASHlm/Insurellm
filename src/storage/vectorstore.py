import uuid
import os
from typing import List, Optional

from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_community.embeddings import HuggingFaceEmbeddings

# ================================
# CONFIG
# ================================

PERSIST_DIR = "/tmp/chroma_db"

os.makedirs(PERSIST_DIR, exist_ok=True)
os.makedirs("/tmp/hf_cache", exist_ok=True)

# ================================
# LAZY EMBEDDING LOADER
# ================================

_embedding_model = None

def get_embedding_model():
    global _embedding_model
    if _embedding_model is None:
        os.environ["TRANSFORMERS_CACHE"] = "/tmp/hf_cache"
        os.environ["HF_HOME"] = "/tmp/hf_cache"
        os.environ["SENTENCE_TRANSFORMERS_HOME"] = "/tmp/hf_cache"
        _embedding_model = HuggingFaceEmbeddings(
            model_name="BAAI/bge-small-en",
            cache_folder="/tmp/hf_cache"
        )
    return _embedding_model

# ================================
# INITIALIZE VECTOR STORE
# ================================

def get_vectorstore(collection_name: str = "policy_docs") -> Chroma:
    return Chroma(
        collection_name=collection_name,
        embedding_function=get_embedding_model(),
        persist_directory=PERSIST_DIR
    )

# ================================
# ADD DOCUMENTS TO VECTOR DB
# ================================

def add_documents(
    vectordb,
    chunks,
    doc_id,
    metadata_extra=None
):
    BATCH_SIZE = 32

    for i in range(0, len(chunks), BATCH_SIZE):
        batch_chunks = chunks[i:i + BATCH_SIZE]

        documents = []
        ids = []

        for j, chunk in enumerate(batch_chunks):
            idx = i + j

            metadata = {
                "doc_id": doc_id,
                "chunk_id": idx
            }

            if metadata_extra:
                metadata.update(metadata_extra)

            documents.append(
                Document(
                    page_content=chunk,
                    metadata=metadata
                )
            )

            ids.append(f"{doc_id}_{idx}_{uuid.uuid4().hex[:6]}")

        vectordb.add_documents(documents=documents, ids=ids)

    vectordb.persist()

# ================================
# RETRIEVER (WITH FILTER)
# ================================

def get_retriever(
    vectordb: Chroma,
    doc_id: Optional[str] = None,
    k: int = 5
):
    search_kwargs = {"k": k}

    if doc_id:
        search_kwargs["filter"] = {"doc_id": doc_id}

    return vectordb.as_retriever(search_kwargs=search_kwargs)

# ================================
# GET ALL DOCUMENTS (FOR BM25)
# ================================

def get_all_documents(
    vectordb: Chroma,
    doc_id: Optional[str] = None
) -> List[Document]:
    results = vectordb.get(include=["documents", "metadatas"])

    documents = []

    for i in range(len(results["documents"])):
        metadata = results["metadatas"][i]

        if doc_id and metadata.get("doc_id") != doc_id:
            continue

        documents.append(
            Document(
                page_content=results["documents"][i],
                metadata=metadata
            )
        )

    return documents

# ================================
# HYBRID SUPPORT LOADER
# ================================

def load_documents_for_bm25(
    vectordb: Chroma,
    doc_id: Optional[str] = None
) -> List[Document]:
    return get_all_documents(vectordb, doc_id)

# ================================
# DELETE DOCUMENTS
# ================================

def delete_document(
    vectordb: Chroma,
    doc_id: str
):
    results = vectordb.get()

    ids_to_delete = []

    for i in range(len(results["ids"])):
        metadata = results["metadatas"][i]

        if metadata.get("doc_id") == doc_id:
            ids_to_delete.append(results["ids"][i])

    if ids_to_delete:
        vectordb.delete(ids=ids_to_delete)
        vectordb.persist()

# ================================
# CLEAR DATABASE
# ================================

def clear_vectorstore(vectordb: Chroma):
    vectordb.delete_collection()