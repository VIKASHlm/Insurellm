from typing import List


def extract_policy_facts(vectordb, llm, doc_id: str):

    # -----------------------------
    # 🔍 RETRIEVER (STRONGER)
    # -----------------------------
    retriever = vectordb.as_retriever(
        search_kwargs={
            "k": 12,   # 🔥 increased recall
            "filter": {"doc_id": doc_id}
        }
    )

    query = """
Extract key insurance details:
- Sum insured
- Waiting period
- Coverage
- Exclusions
- Pre-existing disease rules
"""

    docs = retriever.invoke(query)

    # -----------------------------
    # 🔥 KEYWORD BOOST FILTER
    # -----------------------------
    important_docs = [
        d for d in docs
        if any(word in d.page_content.lower() for word in query.lower().split())
    ]

    if important_docs:
        docs = important_docs[:8]

    context = "\n\n".join([d.page_content for d in docs])

    print("\n🔍 Retrieved Context (FACT EXTRACTION):\n")
    print(context[:500])

    # -----------------------------
    # 🤖 PROMPT
    # -----------------------------
    prompt = f"""
You are an expert insurance analyst.

STRICT RULES:
- Use ONLY the given context
- Extract factual values (numbers, durations, limits)
- Do NOT assume or generalize
- If missing, say "Not found"

Context:
{context}

Provide structured summary:
"""

    return llm.invoke(prompt)