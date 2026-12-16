import pytest
from pydantic import ValidationError
from schemas import JDAnalysis


def test_valid_data_passes():
    JDAnalysis(skills=["Python"], match_score=80, gaps=[], questions=[])


def test_invalid_score_fails():
    with pytest.raises(ValidationError):
        JDAnalysis(skills=[], match_score=150, gaps=[], questions=[])