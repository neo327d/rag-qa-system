from pydantic import BaseModel, Field
from typing import Optional


class DocumentOut(BaseModel):
    id: int
    filename: str
    file_size: int
    file_type: str
    category_id: int | None
    category_name: str | None = None
    status: str
    chunk_count: int
    error_msg: str | None
    created_at: str

    model_config = {"from_attributes": True}


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    parent_id: int = 0
    sort_order: int = 0


class CategoryOut(BaseModel):
    id: int
    name: str
    parent_id: int
    sort_order: int

    model_config = {"from_attributes": True}
