import json


def test_gold_skills_appear_in_jd():
    with open("eval_cases.json", encoding="utf-8") as f:
        cases = json.load(f)
    for c in cases:
        for g in c["gold_skills"]:
            assert g.lower() in c["jd"].lower(), f"{c['id']}: '{g}' not in JD"