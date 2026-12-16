import json
import time
from functools import partial

from llm_analyzer import analyze_with_llm, claude_chat, ollama_chat
from metrics import grounded_rate, question_checks, question_coverage, skill_recall

MODELS = {
    "qwen2.5:3b": partial(ollama_chat, model="qwen2.5:3b"),
    "qwen2.5:7b": partial(ollama_chat, model="qwen2.5:7b"),
    "claude-haiku-5-5": partial(claude_chat, model="claude-haiku-5-5"),
}
MY_SKILLS = {"Python", "FastAPI"}


def run(name: str, chat) -> None:
    with open("eval_cases.json", encoding="utf-8") as f:
        cases = json.load(f)
    ok, recalls, grounds, qscores, qcovs, times = 0, [], [], [], [], []
    for c in cases:
        start = time.time()
        try:
            r = analyze_with_llm(c["jd"], MY_SKILLS, chat=chat, max_retries=0)
            ok += 1
            recalls.append(skill_recall(c["gold_skills"], r.skills))
            grounds.append(grounded_rate(c["jd"], r.skills))
            checks = question_checks(r.questions, r.skills)
            qscores.append(sum(checks.values()) / len(checks))
            cov = question_coverage(c["gold_skills"], r.questions)
            qcovs.append(cov)
            failed = [k for k, v in checks.items() if not v]
            if failed:
                print(f"  [{name}] {c['id']} 題目檢查未過: {failed}")
            print(f"  [{name}] {c['id']} 題目覆蓋: {cov:.0%}")
        except ValueError:
            recalls.append(0.0)
            print(f"  [{name}] {c['id']} 格式驗證失敗")
        times.append(time.time() - start)
    n = len(cases)

    def avg(xs: list[float]) -> float:
        return sum(xs) / len(xs) if xs else 0

    print(
        f"{name:18} 格式 {ok}/{n}  召回 {sum(recalls)/n:.0%}  有據率 {avg(grounds):.0%}  "
        f"題目檢查 {avg(qscores):.0%}  題目覆蓋 {avg(qcovs):.0%}  耗時 {sum(times)/n:.1f}s"
    )


if __name__ == "__main__":
    for name, chat in MODELS.items():
        run(name, chat)