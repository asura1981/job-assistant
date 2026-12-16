from analyzer import analyze_jd


def test_finds_skills_in_jd():
    result = analyze_jd("需要 Python 與 Docker 經驗", my_skills={"Python"})
    assert result.skills == ["Python", "Docker"]


def test_score_and_gaps():
    result = analyze_jd("需要 Python 與 Docker 經驗", my_skills={"Python"})
    assert result.match_score == 50
    assert result.gaps == ["Docker"]
    assert len(result.questions) == 2


def test_no_skills_gives_zero():
    result = analyze_jd("今天天氣很好", my_skills={"Python"})
    assert result.skills == []
    assert result.match_score == 0