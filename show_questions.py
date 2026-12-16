import json
import sys

from llm_analyzer import analyze_with_llm
from run_eval import MODELS, MY_SKILLS

case_id = sys.argv[1] if len(sys.argv) > 1 else "ml-engineer"
with open("eval_cases.json", encoding="utf-8") as f:
    cases = {c["id"]: c for c in json.load(f)}
c = cases[case_id]
print("JD:", c["jd"], "\n")
for name, chat in MODELS.items():
    r = analyze_with_llm(c["jd"], MY_SKILLS, chat=chat, max_retries=0)
    print(f"== {name} ==")
    for q in r.questions:
        print(f"[難度 {q.difficulty}] {q.text}  標籤: {q.tags}")
    print()