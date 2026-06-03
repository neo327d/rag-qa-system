from pydantic import BaseModel


class ChatRequest(BaseModel):
    question: str
    session_id: str | None = None


class ChatHistoryOut(BaseModel):
    id: int
    question: str
    answer: str | None
    sources: list | None
    feedback: int | None
    created_at: str

    model_config = {"from_attributes": True}


class FeedbackIn(BaseModel):
    feedback: int  # 1-点赞 2-点踩
