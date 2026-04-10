from pydantic import BaseModel, field_validator


class FeedbackCreate(BaseModel):
    reaction: str

    @field_validator("reaction")
    def validate_reaction(cls, v: str) -> str:
        value = (v or "").strip().lower()
        allowed = {"inspired", "reread", "thinking"}
        if value not in allowed:
            raise ValueError("reaction 仅支持 inspired/reread/thinking")
        return value
