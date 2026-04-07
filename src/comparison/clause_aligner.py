from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("all-MiniLM-L6-v2")

def align_clauses(old_clauses, new_clauses, threshold=0.65):
    if not old_clauses or not new_clauses:
        return []

    old_emb = model.encode(old_clauses, convert_to_tensor=True)
    new_emb = model.encode(new_clauses, convert_to_tensor=True)

    alignments = []

    for i, old_c in enumerate(old_clauses):
        scores = util.cos_sim(old_emb[i], new_emb)[0]
        best_idx = scores.argmax().item()
        best_score = scores[best_idx].item()

        if best_score >= threshold:
            alignments.append({
                "old": old_c,
                "new": new_clauses[best_idx],
                "score": best_score
            })
        else:
            alignments.append({
                "old": old_c,
                "new": None,
                "score": best_score
            })

    return alignments
