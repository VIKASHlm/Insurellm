import difflib

def detect_changes(alignments):
    changes = []

    for a in alignments:
        old = a["old"]
        new = a["new"]

        if new is None:
            changes.append({
                "change_type": "REMOVED",
                "old_text": old,
                "new_text": None
            })
            continue

        similarity = a["score"]

        if similarity < 0.95:
            diff = list(difflib.unified_diff(
                old.split(),
                new.split(),
                lineterm=""
            ))

            if diff:
                changes.append({
                    "change_type": "MODIFIED",
                    "old_text": old,
                    "new_text": new
                })

    return changes
