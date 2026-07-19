import logging
from typing import List, Tuple,Dict,Any,Optional
from app.models.database import SDKRecommendation
from app.services.llm import call_llm_json

logger = logging.getLogger(__name__)


class SDKDiscoveryService:
    async def discover_and_recommend(
        self, api_title: str, existing_sdks: List[SDKRecommendation], preferred_language: str
    ) -> Tuple[List[Dict[str, Any]], str]:
        """
        Analyze existing SDKs in the database. If a match is found for preferred_language,
        return it. Otherwise, perform a quick LLM-based search/discovery for official SDKs.
        Returns a list of recommendations and the strategy recommendation string.
        """
        preferred_language = preferred_language.lower()
        recommendations = []

        # Check existing database SDK recommendations
        for sdk in existing_sdks:
            if sdk.sdk_language.lower() == preferred_language:
                recommendations.append({
                    "sdk_name": sdk.sdk_name,
                    "sdk_language": sdk.sdk_language,
                    "installation_command": sdk.installation_command
                })

        if recommendations:
            strategy = (
                f"We recommend using the official {preferred_language.capitalize()} SDK "
                f"('{recommendations[0]['sdk_name']}') for integrating with {api_title}."
            )
            return recommendations, strategy

        # If database has no matches, query LLM for online discovery
        logger.info(f"No database SDK recommendations found for {preferred_language}. Querying LLM...")
        
        prompt = (
            f"Identify if there is an official or widely-accepted community SDK or client library "
            f"for the API '{api_title}' in the programming language '{preferred_language}'.\n"
            f"Return your answer ONLY as a JSON object with the following structure:\n"
            f"{{\n"
            f"  \"has_sdk\": true/false,\n"
            f"  \"sdk_name\": \"package-name-or-library-name\",\n"
            f"  \"installation_command\": \"npm install ... / pip install ... / go get ...\"\n"
            f"}}\n"
            f"If there is no official or stable SDK, set \"has_sdk\" to false."
        )

        try:
            result = await call_llm_json(prompt)
            if result.get("has_sdk") and result.get("sdk_name"):
                sdk_rec = {
                    "sdk_name": result["sdk_name"],
                    "sdk_language": preferred_language,
                    "installation_command": result.get("installation_command", "")
                }
                recommendations.append(sdk_rec)
                strategy = (
                    f"Recommended Strategy: SDK-based Integration. "
                    f"Use the official/community {preferred_language.capitalize()} library '{sdk_rec['sdk_name']}'."
                )
            else:
                strategy = (
                    f"Recommended Strategy: Direct REST Client. "
                    f"No official SDK was found for {preferred_language.capitalize()}. "
                    f"We recommend generating a custom REST client wrapper."
                )
        except Exception as e:
            logger.error(f"Error during SDK discovery: {e}")
            strategy = (
                f"Recommended Strategy: Direct REST Client. "
                f"Please build a custom REST client to interface with {api_title}."
            )

        return recommendations, strategy


sdk_discovery_service = SDKDiscoveryService()
from typing import Dict, Any # importing locally to prevent typing lookup issues
