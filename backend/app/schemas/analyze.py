from typing import List, Optional, Any
from pydantic import BaseModel, HttpUrl, Field


class AnalyzeRequest(BaseModel):
    doc_url: str = Field(..., description="The URL of the API documentation to analyze.")
    use_case: str = Field(..., description="The intended developer use case for this API.")


class EndpointSchema(BaseModel):
    id: int
    path: str
    method: str
    description: Optional[str] = None
    request_schema: Optional[Any] = None
    response_schema: Optional[Any] = None

    class Config:
        from_attributes = True


class SDKRecommendationSchema(BaseModel):
    id: int
    sdk_name: str
    sdk_language: str
    installation_command: str

    class Config:
        from_attributes = True


class AnalyzeResponse(BaseModel):
    api_id: int
    title: str
    authentication: str
    endpoints: List[EndpointSchema]
    recommended_endpoints: List[EndpointSchema]
    sdk_recommendations: List[SDKRecommendationSchema]
    strategy_recommendation: str = Field(
        ..., description="Recommended integration strategy (SDK-based or direct REST client)"
    )
