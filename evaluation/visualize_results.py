import matplotlib.pyplot as plt

# -----------------------------
# 📊 MANUAL METRICS
# -----------------------------
metrics = {
    "Policy 1": 0.85,
    "Policy 2": 0.78,
    "Comparison": 0.92,
    "Retrieval": 0.80,
    "Answer Quality": 0.83,
    "Overall": 0.84
}

names = list(metrics.keys())
values = list(metrics.values())

# -----------------------------
# 📊 BAR CHART
# -----------------------------
plt.figure(figsize=(10, 6))
plt.bar(names, values)

plt.title("RAG System Evaluation Metrics")
plt.ylabel("Score")
plt.ylim(0, 1)

for i, v in enumerate(values):
    plt.text(i, v + 0.02, f"{v:.2f}", ha='center')

plt.tight_layout()
plt.show()

import numpy as np

labels = names
stats = values

angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
stats += stats[:1]
angles += angles[:1]

plt.figure(figsize=(6, 6))
ax = plt.subplot(111, polar=True)

ax.plot(angles, stats)
ax.fill(angles, stats, alpha=0.2)

ax.set_thetagrids(np.degrees(angles[:-1]), labels)
ax.set_title("System Performance Radar Chart")

plt.show()
precision = 0.86
recall = 0.81
f1 = 2 * (precision * recall) / (precision + recall)

print(f"Precision: {precision:.2f}")
print(f"Recall: {recall:.2f}")
print(f"F1 Score: {f1:.2f}")