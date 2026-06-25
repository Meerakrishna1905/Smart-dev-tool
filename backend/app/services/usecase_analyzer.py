import logging
from typing import List, Dict, Any
from app.models.database import Endpoint
from app.prompts.templates import USE_CASE_RANKING_PROMPT
from app.services.llm import call_llm_json

logger = logging.getLogger(__name__)


class UseCaseAnalyzerService:
    async def analyze_relevance(
        self, endpoints: List[Endpoint], use_case: str
    ) -> List[Endpoint]:
        """
        Ranks and filters a list of endpoints based on the user's intended usecase.
        Returns the subset of endpoints recommended for the usecase, ordered by relevance.
        """
        if not endpoints:
            return []

        # Format endpoints for the LLM prompt
        endpoints_str_list = []
        id_to_endpoint = {}
        for ep in endpoints:
            id_to_endpoint[ep.id] = ep
            endpoints_str_list.append(
                f"- ID: {ep.id} | Path: {ep.path} | Method: {ep.method} | Description: {ep.description or 'No description'}"
            )
        
        endpoints_list_formatted = "\n".join(endpoints_str_list)
        prompt = USE_CASE_RANKING_PROMPT.format(
            use_case=use_case,
            endpoints_list=endpoints_list_formatted
        )

        try:
            result = await call_llm_json(prompt)
            recommended_ids = result.get("recommended_endpoint_ids", [])
            
            logger.info(f"LLM recommended endpoint IDs: {recommended_ids}")
            
            # Map recommended IDs back to Endpoint models, preserving the order
            recommended_endpoints: List[Endpoint] = []
            for ep_id in recommended_ids:
                # Handle cases where LLM might output ID as string or integer
                try:
                    int_id = int(ep_id)
                    if int_id in id_to_endpoint:
                        recommended_endpoints.append(id_to_endpoint[int_id])
                except (ValueError, TypeError):
                    continue

            # Fallback in case LLM returned empty or invalid IDs:
            # return first 3 endpoints as a fallback recommendation
            if not recommended_endpoints:
                logger.warning("LLM returned empty or invalid recommendations. Falling back to default list.")
                recommended_endpoints = endpoints[:3]

            return recommended_endpoints

        except Exception as e:
            logger.error(f"Error during usecase endpoint ranking: {e}")
            # Safe fallback: return first 3 endpoints
            return endpoints[:3]


usecase_analyzer_service = UseCaseAnalyzerService()
