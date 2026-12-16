from schemas import Question

def skill_recall(gold: list[str], predicted: list[str]) -> float:
    """Share of gold skills found in predicted (case-insensitive, partial match)."""
    if not gold:
        return 1.0
    pred = [p.lower() for p in predicted]
    hits = sum(1 for g in gold if any(g.lower() in p for p in pred))
    return hits / len(gold)

def grounded_rate(jd_text: str, predicted: list[str]) -> float:
    """Share of predicted skills that literally appear in the JD text."""
    if not predicted:
        return 1.0
    jd = jd_text.lower()
    return sum(1 for p in predicted if p.lower() in jd) / len(predicted)

def question_checks(questions: list[Question], skills: list[str]) -> dict[str, bool]:
    """Rule-based quality checks on generated interview questions."""
    n = len(questions)
    levels = {q.difficulty for q in questions}
    sk = [s.lower() for s in skills]

    def related(q: Question) -> bool:
        return any(t.lower() in s or s in t.lower() for t in q.tags for s in sk)

    return {
        "count_ok": 2 <= n <= 3,
        "difficulty_spread": n < 3 or len(levels) >= 2,
        "tags_related": n > 0 and all(related(q) for q in questions),
        "no_duplicates": len({q.text for q in questions}) == n,
    }

def question_coverage(gold: list[str], questions: list[Question]) -> float:
    """Share of gold skills mentioned in any question text or tag."""
    if not gold:
        return 1.0
    blob = " ".join(q.text + " " + " ".join(q.tags) for q in questions).lower()
    return sum(1 for g in gold if g.lower() in blob) / len(gold)