import pytest
from llm_analyzer import analyze_with_llm, build_prompt

VALID = '{"skills":["Python","Docker"],"questions":[]}'


def test_valid_output_passes():
    result = analyze_with_llm("JD", {"Python"}, chat=lambda p: VALID)
    assert result.skills == ["Python", "Docker"]


def test_gaps_and_score_computed_by_code():
    result = analyze_with_llm("JD", {"Python"}, chat=lambda p: VALID)
    assert result.gaps == ["Docker"]
    assert result.match_score == 50


def test_retries_after_bad_output():
    outputs = iter(["not json", VALID])
    result = analyze_with_llm("JD", {"Python"}, chat=lambda p: next(outputs))
    assert result.skills == ["Python", "Docker"]


def test_gives_up_after_max_retries():
    with pytest.raises(ValueError):
        analyze_with_llm("JD", {"Python"}, chat=lambda p: "bad", max_retries=1)


def test_prompt_does_not_contain_my_skills():
    assert "FastAPI" not in build_prompt("需要 Docker")

def test_strips_code_fence():
    fenced = "```json\n" + VALID + "\n```"
    result = analyze_with_llm("JD", {"Python"}, chat=lambda p: fenced)
    assert result.skills == ["Python", "Docker"]