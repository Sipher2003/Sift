"""Resume ranking service."""

from collections import defaultdict


#"""rows: (resume_id, content, score) from store.search_chunks"""

def top_resumes(rows, k: int = 10) -> list[tuple[int, float]]:
    by_resume = defaultdict(list)
    for resume_id, _content, score in rows:
        by_resume[resume_id].append(float(score))
    ranked = []
    for rid, scores in by_resume.items():
        top3 = sorted(scores, reverse=True)[:3]
        ranked.append((rid, sum(top3) / len(top3)))
        ranked.sort(key=lambda x: x[1], reverse=True)
    return ranked[:k]


