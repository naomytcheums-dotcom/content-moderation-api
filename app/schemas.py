from pydantic import BaseModel, Field


class ModerateRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Text content to moderate.")


class CategoryScores(BaseModel):
    hate_speech: float = Field(0.0, ge=0, le=1)
    violence: float = Field(0.0, ge=0, le=1)
    sexual_content: float = Field(0.0, ge=0, le=1)
    harassment: float = Field(0.0, ge=0, le=1)
    self_harm: float = Field(0.0, ge=0, le=1)
    spam: float = Field(0.0, ge=0, le=1)


class ModerateResponse(BaseModel):
    flagged: bool = Field(..., description="True if any category exceeds a safe threshold.")
    categories: CategoryScores
    flagged_categories: list[str] = Field(default_factory=list)
    severity: str = Field(..., description="none, low, medium, or high")
    explanation: str
