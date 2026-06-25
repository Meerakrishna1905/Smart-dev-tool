import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db
from app.schemas.analyze import AnalyzeRequest, AnalyzeResponse, EndpointSchema, SDKRecommendationSchema
from app.services.doc_fetcher import doc_fetcher_service
from app.services.doc_analyzer import doc_analyzer_service
from app.services.usecase_analyzer import usecase_analyzer_service
from app.services.sdk_discovery import sdk_discovery_service

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/", response_model=AnalyzeResponse)
async def analyze_api(
    payload: AnalyzeRequest, db: AsyncSession = Depends(get_db)
):
    """
    Crawls, parses, and analyzes API documentation for a given URL and use case.
    """
    try:
        # Step 1: Crawl & store documentation
        doc = await doc_fetcher_service.fetch_and_store(db, payload.doc_url)
        
        # Step 2: Analyze doc (extract auth, endpoints, and SDKs)
        auth_method, endpoints, sdks = await doc_analyzer_service.analyze(db, doc)
        
        # Step 3: Match endpoints against use case
        recommended_endpoints = await usecase_analyzer_service.analyze_relevance(
            endpoints, payload.use_case
        )
        
        # Step 4: Determine integration strategy based on availability of SDKs.
        # Since no language is explicitly requested during this step, check if any SDK is found.
        if sdks:
            strategy_recommendation = (
                f"We found official SDKs for the following languages: "
                f"{', '.join([s.sdk_language.capitalize() for s in sdks])}. "
                f"It is highly recommended to use an official SDK for integration when available."
            )
        else:
            strategy_recommendation = (
                "No official SDKs were detected in the documentation. We recommend generating a custom "
                "REST-based client wrapper for your targeted endpoints."
            )

        return AnalyzeResponse(
            api_id=doc.id,
            title=doc.title or "API Documentation",
            authentication=auth_method,
            endpoints=[EndpointSchema.model_validate(ep) for ep in endpoints],
            recommended_endpoints=[EndpointSchema.model_validate(rep) for rep in recommended_endpoints],
            sdk_recommendations=[SDKRecommendationSchema.model_validate(sdk) for sdk in sdks],
            strategy_recommendation=strategy_recommendation
        )

    except Exception as e:
        logger.error(f"Error during API analysis: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during analysis: {str(e)}"
        )
