from llm_analyzer import analyze_with_llm

jd = "需要 Python、FastAPI 與 Docker 經驗，熟悉 LLM API 與 Playwright 測試。"
result = analyze_with_llm(jd, {"Python", "FastAPI"})
print(result.model_dump_json(indent=2))