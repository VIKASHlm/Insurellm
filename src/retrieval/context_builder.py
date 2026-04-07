from src.retrieval.hybrid_retriever import HybridRetriever
from src.storage.vectorstore import load_documents_for_bm25


def get_hybrid_context(vectordb, query, doc_id, k=5):
    docs = load_documents_for_bm25(vectordb, doc_id)

    retriever = HybridRetriever(
        vectordb=vectordb,
        documents=docs,
        k=k
    )

    results = retriever.hybrid_search(
        query=query,
        filter={"doc_id": doc_id}
    )

    return "\n\n".join([doc.page_content for doc in results])