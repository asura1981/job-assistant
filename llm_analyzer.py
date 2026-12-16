import json
from typing import Callable

import anthropic
import requests
from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError

from schemas import JDAnalysis, Question

load_dotenv()
OLLAMA_URL = "http://localhost:11434/api/chat"


class JDExtraction(BaseModel):
    """What the LLM produces; gaps and score are computed in code."""

    skills: list[str]
    questions: list[Question]


def ollama_chat(prompt: str, model: str = "qwen2.5:3b") -> str:
    """Send a prompt to a local Ollama model and return the raw text."""
    resp = requests.post(
        OLLAMA_URL,
        json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "format": JDExtraction.model_json_schema(),
            "options": {"temperature": 0, "seed": 42},
        },
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"]


def claude_chat(prompt: str, model: str = "claude-haiku-5-5") -> str:
    """Send a prompt to a Claude model via the API and return the raw text."""
    client = anthropic.Anthropic()
    schema = json.dumps(JDExtraction.model_json_schema(), ensure_ascii=False)
    message = client.messages.create(
        model=model,
        max_tokens=1500,
        system=f"只輸出符合此 JSON Schema 的 JSON，不要任何說明文字：{schema}",
        messages=[{"role": "user", "content": prompt}],
    )
    return "".join(b.text for b in message.content if b.type == "text")


def extract_json(raw: str) -> str:
    """Strip markdown code fences that some models wrap around JSON."""
    text = raw.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else ""
        text = text.rsplit("```", 1)[0]
    return text.strip()


def build_prompt(jd_text: str) -> str:
    return (
        "你是求職助理。分析下面的職缺描述，只輸出 JSON。\n"
        "skills：職缺描述中提到的所有技能、工具與領域，使用原文名稱。\n"
        "questions：2~3 個面試題（difficulty 為 1~5）。\n\n"
        f"職缺描述：\n{jd_text}"
    )


def compute_match(skills: list[str], my_skills: set[str]) -> tuple[list[str], int]:
    """Return (gaps, score) by comparing JD skills with my skills."""
    mine = [m.lower() for m in my_skills]
    gaps = [s for s in skills if not any(m in s.lower() for m in mine)]
    score = round(100 * (len(skills) - len(gaps)) / len(skills)) if skills else 0
    return gaps, score


def analyze_with_llm(
    jd_text: str,
    my_skills: set[str],
    chat: Callable[[str], str] = ollama_chat,
    max_retries: int = 2,
) -> JDAnalysis:
    """Extract skills with an LLM, validate with Pydantic, compute match in code."""
    prompt = build_prompt(jd_text)
    last_error: ValidationError | None = None
    for _ in range(max_retries + 1):
        raw = chat(prompt)
        try:
            data = JDExtraction.model_validate_json(extract_json(raw))
        except ValidationError as e:
            last_error = e
            prompt += f"\n\n上次輸出格式錯誤：{e}\n請只輸出符合格式的 JSON。"
            continue
        gaps, score = compute_match(data.skills, my_skills)
        return JDAnalysis(
            skills=data.skills, match_score=score, gaps=gaps, questions=data.questions
        )
    raise ValueError(f"LLM output failed validation: {last_error}")