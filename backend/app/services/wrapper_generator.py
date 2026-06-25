import logging
import json
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.database import Endpoint, GeneratedWrapper
from app.repositories.endpoint import endpoint_repo
from app.repositories.api_doc import api_doc_repo
from app.repositories.wrapper import wrapper_repo
from app.prompts.templates import WRAPPER_GENERATION_PROMPT
from app.services.llm import call_llm_text, call_llm_json

logger = logging.getLogger(__name__)


class WrapperGeneratorService:
    async def generate(
        self, db: AsyncSession, language: str, endpoint_ids: List[int]
    ) -> str:
        """
        Retrieves endpoints by ID, extracts authentication details, generates the API client
        wrapper in the target language via LLM, and persists it in the database.
        """
        if not endpoint_ids:
            raise ValueError("Endpoint IDs list cannot be empty")

        # Load endpoints
        endpoints: List[Endpoint] = []
        for ep_id in endpoint_ids:
            ep = await endpoint_repo.get(db, ep_id)
            if ep:
                endpoints.append(ep)

        if not endpoints:
            raise ValueError("No valid endpoints found for the provided IDs")

        api_id = endpoints[0].api_id
        doc = await api_doc_repo.get(db, api_id)
        if not doc:
            raise ValueError(f"API documentation record not found for ID {api_id}")

        # Gather authentication details
        auth_details = await self._determine_auth_details(doc.processed_content or "")

        # Format endpoint details for prompt
        endpoints_details_list = []
        for ep in endpoints:
            req_schema = json.dumps(ep.request_schema, indent=2) if ep.request_schema else "None"
            resp_schema = json.dumps(ep.response_schema, indent=2) if ep.response_schema else "None"
            
            ep_str = (
                f"Path: {ep.path}\n"
                f"Method: {ep.method}\n"
                f"Description: {ep.description or 'No description'}\n"
                f"Request Schema:\n{req_schema}\n"
                f"Response Schema:\n{resp_schema}\n"
                f"---"
            )
            endpoints_details_list.append(ep_str)

        endpoints_details = "\n".join(endpoints_details_list)

        prompt = WRAPPER_GENERATION_PROMPT.format(
            language=language.capitalize(),
            endpoints_details=endpoints_details,
            auth_details=auth_details
        )

        logger.info(f"Generating client wrapper in {language} for API ID {api_id}...")
        
        # Invoke LLM to generate code
        generated_code = await call_llm_text(prompt)
        
        # Clean potential markdown backticks from LLM output
        clean_code = generated_code.strip()
        if clean_code.startswith("```"):
            lines = clean_code.split("\n")
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            clean_code = "\n".join(lines).strip()

        # Save generated wrapper
        obj_in = {
            "api_id": api_id,
            "language": language.lower(),
            "generated_code": clean_code
        }
        await wrapper_repo.create(db, obj_in=obj_in)
        
        return clean_code

    async def _determine_auth_details(self, content: str) -> str:
        """Quickly summarize authentication guidelines from text to pass to generator."""
        if not content:
            return "No authentication details provided in documentation."
            
        snippet = content[:15000]
        prompt = (
            "Analyze this API documentation snippet and extract the authentication details "
            "(e.g., header format, query parameters, signature generation). Write a short paragraph "
            "explaining exactly how a client wrapper must authenticate requests.\n\n"
            f"Documentation:\n{snippet}"
        )
        try:
            return await call_llm_text(prompt)
        except Exception:
            return "Authenticate using Bearer token / API Key in the request header."


wrapper_generator_service = WrapperGeneratorService()
