import re

from schemas import JDAnalysis, Question

KNOWN_SKILLS = ["Python", "FastAPI", "SQL", "Git", "Docker", "Playwright", "LLM", "RAG"]
MY_SKILLS = {"Python", "FastAPI", "LLM", "Playwright"}  # 先隨便放，之後換成你的經歷


def analyze_jd(jd_text: str, my_skills: set[str] = MY_SKILLS) -> JDAnalysis:
    """Fake analyzer: keyword matching only, no LLM yet."""
    found = [
        s for s in KNOWN_SKILLS
        if re.search(rf"(?<![A-Za-z]){re.escape(s)}(?![A-Za-z])", jd_text, re.I)
    ]
    gaps = [s for s in found if s not in my_skills]
    score = round(100 * (len(found) - len(gaps)) / len(found)) if found else 0
    questions = [
        Question(text=f"請說明你使用 {s} 的經驗", difficulty=2, tags=[s])
        for s in found
    ]
    return JDAnalysis(skills=found, match_score=score, gaps=gaps, questions=questions)