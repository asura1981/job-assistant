from metrics import skill_recall, grounded_rate
from metrics import question_checks
from schemas import Question


def test_half_found():
    assert skill_recall(["Python", "Docker"], ["python"]) == 0.5


def test_partial_name_counts():
    assert skill_recall(["Python"], ["Python 3.11"]) == 1.0


def test_empty_gold_is_one():
    assert skill_recall([], ["x"]) == 1.0

def test_all_grounded():
    assert grounded_rate("需要 Python 與 Docker", ["python", "Docker"]) == 1.0


def test_invented_skill_lowers_rate():
    assert grounded_rate("需要 Python", ["Python", "FastAPI"]) == 0.5


def test_empty_prediction_is_one():
    assert grounded_rate("x", []) == 1.0

def q(text, difficulty, tags):
    return Question(text=text, difficulty=difficulty, tags=tags)


def test_good_questions_pass_all():
    qs = [q("A", 2, ["Python"]), q("B", 4, ["Docker"])]
    assert all(question_checks(qs, ["Python", "Docker"]).values())


def test_wrong_count_fails():
    assert not question_checks([q("A", 2, ["Python"])], ["Python"])["count_ok"]


def test_same_difficulty_for_three_fails_spread():
    qs = [q("A", 3, ["Python"]), q("B", 3, ["Python"]), q("C", 3, ["Python"])]
    assert not question_checks(qs, ["Python"])["difficulty_spread"]


def test_unrelated_tag_fails():
    qs = [q("A", 2, ["烹飪"]), q("B", 4, ["Python"])]
    assert not question_checks(qs, ["Python"])["tags_related"]


def test_duplicate_text_fails():
    qs = [q("A", 2, ["Python"]), q("A", 4, ["Python"])]
    assert not question_checks(qs, ["Python"])["no_duplicates"]