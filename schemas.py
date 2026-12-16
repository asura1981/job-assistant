from pydantic import BaseModel, Field


class Question(BaseModel):
    text: str
    difficulty: int = Field(ge=1, le=5)
    tags: list[str]


class JDAnalysis(BaseModel):
    skills: list[str]
    match_score: int = Field(ge=0, le=100)
    gaps: list[str]
    questions: list[Question]