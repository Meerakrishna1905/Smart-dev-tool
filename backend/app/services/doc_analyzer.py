import logging
from typing import Dict, Any, List, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.database import APIDocumentation, Endpoint, SDKRecommendation
from app.repositories.endpoint import endpoint_repo
from app.repositories.sdk import sdk_repo
from app.repositories.api_doc import api_doc_repo
from app.prompts.templates import DOC_ANALYSIS_PROMPT
from app.services.llm import call_llm_json, call_llm_text

logger = logging.getLogger(__name__)


class DocAnalyzerService:
    async def analyze(
        self, db: AsyncSession, doc: APIDocumentation
    ) -> Tuple[str, List[Endpoint], List[SDKRecommendation]]:
        """
        Analyzes documentation content. If endpoints already exist in DB, retrieves them.
        Otherwise, uses LLM to parse schemas, endpoints, and auth, then persists them.
        """
        existing_endpoints = await endpoint_repo.get_by_api_id(db, doc.id)
        existing_sdks = await sdk_repo.get_by_api_id(db, doc.id)

        if existing_endpoints:
            logger.info(f"Endpoints already analyzed for API doc ID {doc.id}. Retrieving from database.")
            # Retrieve authentication method dynamically from processed content
            auth_method = await self._extract_auth_only(doc.processed_content or "")
            return auth_method, existing_endpoints, existing_sdks

        logger.info(f"No existing endpoints found for API doc ID {doc.id}. Running LLM analyzer...")
        
        # Limit text content to prevent token overflow and speed up LLM analysis
        content = doc.processed_content or ""
        if len(content) > 25000:
            logger.warning("Documentation text is very large. Truncating to first 20,000 and last 5,000 characters.")
            content = content[:20000] + "\n... [TRUNCATED] ...\n" + content[-5000:]

        prompt = DOC_ANALYSIS_PROMPT.format(doc_text=content)
        
        # Run JSON LLM call
        analysis_data = await call_llm_json(prompt)
        
        # Update title if it is default
        title = analysis_data.get("title", doc.title or "API Documentation")
        if doc.title != title:
            await api_doc_repo.update(db, db_obj=doc, obj_in={"title": title})

        auth_method = analysis_data.get("authentication", "No authentication method found.")

        # Save endpoints
        endpoints: List[Endpoint] = []
        endpoints_data = analysis_data.get("endpoints", [])
        for ep_data in endpoints_data:
            obj_in = {
                "api_id": doc.id,
                "path": ep_data.get("path", ""),
                "method": ep_data.get("method", "GET").upper(),
                "description": ep_data.get("description", ""),
                "request_schema": ep_data.get("request_schema"),
                "response_schema": ep_data.get("response_schema")
            }
            if obj_in["path"]:
                endpoint_obj = await endpoint_repo.create(db, obj_in=obj_in)
                endpoints.append(endpoint_obj)

        # Save SDK recommendations
        sdks: List[SDKRecommendation] = []
        sdks_data = analysis_data.get("sdk_recommendations", [])
        for sdk_data in sdks_data:
            obj_in = {
                "api_id": doc.id,
                "sdk_name": sdk_data.get("sdk_name", ""),
                "sdk_language": sdk_data.get("sdk_language", ""),
                "installation_command": sdk_data.get("installation_command", "")
            }
            if obj_in["sdk_name"]:
                sdk_obj = await sdk_repo.create(db, obj_in=obj_in)
                sdks.append(sdk_obj)

        logger.info(f"Analysis completed. Saved {len(endpoints)} endpoints and {len(sdks)} SDKs.")
        return auth_method, endpoints, sdks

    async def _extract_auth_only(self, content: str) -> str:
        """Helper to quickly summarize auth method from text when endpoints are cached."""
        if not content:
            return "No authentication method found."
        
        # Limit prompt size
        snippet = content[:15000]
        prompt = (
            "Analyze the following API documentation snippet and extract ONLY the authentication method "
            "(e.g., Bearer Token in Authorization header, apiKey query param). "
            "Return a short sentence describing how to authenticate.\n\n"
            f"Snippet:\n{snippet}"
        )
        try:
            return await call_llm_text(prompt)
        except Exception:
            return "Bearer Token / API Key (Refer to docs)"


doc_analyzer_service = DocAnalyzerService()
