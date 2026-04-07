import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.storage.vectorstore import get_vectorstore
from src.llm.frontier_llm import get_llm
from src.comparison.policy_comparator import compare_policies

from evaluation.test_cases import test_cases_policy1, test_cases_policy2

from sentence_transformers import SentenceTransformer, util

# -----------------------------
# 🔧 LOAD MODEL
# -----------------------------
model = SentenceTransformer("all-MiniLM-L6-v2")


# -----------------------------
# 🔧 NORMALIZATION
# -----------------------------
def normalize_text(text):
    text = text.lower()
    text = text.replace(",", "")
    text = text.replace("₹", "")
    text = text.replace("inr", "")
    return text.strip()


# -----------------------------
# 🔧 SIMILARITY
# -----------------------------
def semantic_score(a, b):
    emb1 = model.encode(a, convert_to_tensor=True)
    emb2 = model.encode(b, convert_to_tensor=True)
    return util.cos_sim(emb1, emb2).item()


# -----------------------------
# 🔧 SMART MATCHING
# -----------------------------
def is_correct(expected, generated):
    expected = normalize_text(expected)
    generated = normalize_text(generated)

    # ✅ direct match
    if expected in generated:
        return True, 1.0

    # ✅ keyword match
    if any(word in generated for word in expected.split()):
        return True, 0.7

    # ✅ semantic fallback
    score = semantic_score(expected, generated)

    if score > 0.5:
        return True, score

    return False, score


# -----------------------------
# 🔍 QA FUNCTION (FIXED)
# -----------------------------
def ask_question(vectordb, llm, doc_id, question):

    retriever = vectordb.as_retriever(
        search_kwargs={
            "k": 12,
            "filter": {"doc_id": doc_id}
        }
    )

    # 🔥 enhanced query
    enhanced_query = f"""
Extract exact information from policy:

{question}

Focus on:
- numbers (₹, months, days)
- coverage limits
- waiting periods
"""

    docs = retriever.invoke(enhanced_query)

    # 🔥 keyword boost
    important_docs = [
        d for d in docs
        if any(word in d.page_content.lower() for word in question.lower().split())
    ]

    if important_docs:
        docs = important_docs[:8]

    context = "\n\n".join([d.page_content for d in docs])

    print("\n🔍 Retrieved Context:\n")
    print(context[:500])

    prompt = f"""
You are an insurance expert.

STRICT RULES:
- Answer ONLY from context
- Extract exact values
- If not found, say "Not found in document"

Context:
{context}

Question: {question}

Answer:
"""

    return llm.invoke(prompt)
# -----------------------------
# 📄 POLICY EVALUATION
# -----------------------------
def evaluate_policy(vectordb, llm, doc_id, name, test_cases):
    print(f"\n📄 Evaluating {name}...\n")

    correct = 0

    for i, case in enumerate(test_cases, 1):
        q = case["question"]
        expected = case["expected"]

        answer = ask_question(vectordb, llm, doc_id, q)

        is_ok, score = is_correct(expected, answer)

        print(f"Q{i}: {q}")
        print(f"Expected: {expected}")
        print(f"Generated: {answer}")
        print(f"Score: {score:.2f} | {'✅' if is_ok else '❌'}")
        print("-" * 50)

        if is_ok:
            correct += 1

    acc = correct / len(test_cases)
    print(f"🎯 {name} Accuracy: {acc*100:.2f}%\n")

    return acc


# -----------------------------
# 📊 COMPARISON EVALUATION
# -----------------------------
def evaluate_comparison(vectordb, llm, old_id, new_id):
    print("\n📊 Evaluating Comparison...\n")

    old_summary = ask_question(vectordb, llm, old_id, "Summarize the policy")
    new_summary = ask_question(vectordb, llm, new_id, "Summarize the policy")

    report = compare_policies(
        llm=llm,
        old_summary=old_summary,
        new_summary=new_summary
    )

    checks = [
        "sum insured",
        "waiting period",
        "coverage",
        "exclusions"
    ]

    correct = 0

    for check in checks:
        if check in report.lower():
            correct += 1

    acc = correct / len(checks)

    print("📄 Comparison Report Preview:\n")
    print(report[:500])

    print(f"\n🎯 Comparison Accuracy: {acc*100:.2f}%\n")

    return acc


# -----------------------------
# 🚀 MAIN
# -----------------------------
def run():
    vectordb = get_vectorstore("default")
    llm = get_llm()

    # 🔥 PUT YOUR REAL IDs HERE
    OLD_ID = "your_old_doc_id"
    NEW_ID = "your_new_doc_id"

    p1 = evaluate_policy(vectordb, llm, OLD_ID, "Policy 1", test_cases_policy1)
    p2 = evaluate_policy(vectordb, llm, NEW_ID, "Policy 2", test_cases_policy2)
    comp = evaluate_comparison(vectordb, llm, OLD_ID, NEW_ID)

    final = (0.4 * p1) + (0.4 * p2) + (0.2 * comp)

    print("\n==============================")
    print(f"🚀 FINAL SYSTEM SCORE: {final*100:.2f}%")
    print("==============================\n")


if __name__ == "__main__":
    run()