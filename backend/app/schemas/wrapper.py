from typing import List
from pydantic import BaseModel, Field
from datetime import datetime


class GenerateWrapperRequest(BaseModel):
    language: str = Field(..., description="Target language (e.g. python, java, javascript, typescript, go)")
    endpoint_ids: List[int] = Field(..., description="List of endpoint IDs to include in the client wrapper")


class WrapperResponse(BaseModel):
    generated_code: str = Field(..., description="The generated source code for the wrapper client")


class WrapperDetailResponse(BaseModel):
    id: int
    api_id: int
    language: str
    generated_code: str
    created_at: datetime

    class Config:
        from_attributes = True
