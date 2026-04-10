from pydantic import BaseModel, field_validator


class NoteUpsert(BaseModel):
    content: str

    @field_validator("content")
    def validate_content(cls, v: str) -> str:
        value = (v or "").strip()
        if len(value) == 0:
            raise ValueError("笔记内容不能为空")
        if len(value) > 5000:
            raise ValueError("笔记内容最多5000字符")
        return value
