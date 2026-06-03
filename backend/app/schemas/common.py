from pydantic import BaseModel
from typing import Any


class ConfigUpdate(BaseModel):
    config_key: str
    config_value: str


class ConfigOut(BaseModel):
    config_key: str
    config_value: str
    description: str | None

    model_config = {"from_attributes": True}


class DashboardStats(BaseModel):
    total_docs: int
    total_chunks: int
    total_qa: int
    today_qa: int
    parse_success_rate: float


class TrendItem(BaseModel):
    date: str
    count: int
