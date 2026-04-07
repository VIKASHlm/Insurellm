from rank_bm25 import BM25Okapi
import numpy as np


class HybridRetriever:
    def __init__(self, vectordb, documents, k=3):
        """
        vectordb: Chroma vector store
        documents: list of LangChain Documents
        """
        self.vectordb = vectordb
        self.documents = documents
        self.k = k

        # Prepare BM25 corpus
        self.texts = [doc.page_content for doc in documents]
        self.tokenized_corpus = [text.split() for text in self.texts]

        self.bm25 = BM25Okapi(self.tokenized_corpus)

    def bm25_search(self, query, top_k=5):
        tokenized_query = query.split()
        scores = self.bm25.get_scores(tokenized_query)

        top_indices = np.argsort(scores)[::-1][:top_k]
        return [self.documents[i] for i in top_indices]

    def vector_search(self, query, top_k=5, filter=None):
        return self.vectordb.similarity_search(
            query,
            k=top_k,
            filter=filter
        )

    def hybrid_search(self, query, filter=None):
        # Step 1: Vector search
        vector_docs = self.vector_search(query, self.k, filter)

        # Step 2: BM25 search
        bm25_docs = self.bm25_search(query, self.k)

        # Step 3: Merge + Deduplicate
        all_docs = vector_docs + bm25_docs

        seen = set()
        unique_docs = []
        for doc in all_docs:
            if doc.page_content not in seen:
                seen.add(doc.page_content)
                unique_docs.append(doc)

        return unique_docs[:self.k]