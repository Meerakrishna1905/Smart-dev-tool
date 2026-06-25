DOC_ANALYSIS_PROMPT = """You are an expert API parser. Your task is to analyze the following API documentation text and extract:
1. The API Title.
2. The authentication method (e.g. Bearer Token in Authorization header, apiKey query param, basic auth, etc.).
3. A list of API endpoints with paths, HTTP methods, description, request schema, and response schema.
4. Any official SDKs mentioned in the documentation for various programming languages, along with installation commands.

Provide the result as a raw JSON object with the following structure. Do NOT wrap the JSON in ```json markdown formatting, return ONLY the raw JSON.

{{
  "title": "API Name",
  "authentication": "Bearer token via 'Authorization: Bearer <token>' header",
  "endpoints": [
    {{
      "path": "/v1/users",
      "method": "POST",
      "description": "Create a new user",
      "request_schema": {{
        "type": "object",
        "properties": {{
          "email": {{ "type": "string" }},
          "name": {{ "type": "string" }}
        }},
        "required": ["email"]
      }},
      "response_schema": {{
        "type": "object",
        "properties": {{
          "id": {{ "type": "integer" }},
          "email": {{ "type": "string" }},
          "created_at": {{ "type": "string" }}
        }}
      }}
    }}
  ],
  "sdk_recommendations": [
    {{
      "sdk_name": "@stripe/stripe-node",
      "sdk_language": "javascript",
      "installation_command": "npm install @stripe/stripe-node"
    }}
  ]
}}

API Documentation Text:
---
{doc_text}
---
"""

USE_CASE_RANKING_PROMPT = """You are an API integration expert. You are given:
1. A user's intended usecase: "{use_case}"
2. A list of available API endpoints:
{endpoints_list}

Select and rank the most relevant endpoints that are needed to satisfy the user's usecase. 
Return your response ONLY as a JSON object containing an ordered array of the relevant endpoint IDs. Do not include markdown formatting.

Format:
{{
  "recommended_endpoint_ids": [1, 3, 5],
  "rationale": "We selected endpoint 1 to authenticate/retrieve user information, endpoint 3 to fetch products, and endpoint 5 to create the order."
}}
"""

WRAPPER_GENERATION_PROMPT = """You are a senior staff engineer. Generate a production-ready, clean, idiomatic API client wrapper in {language} for the following endpoints:

Endpoints:
{endpoints_details}

Authentication Details:
{auth_details}

Requirements for the generated code:
1. Handle authentication automatically (e.g., in a constructor, class initializer, or client configurations).
2. Handle HTTP errors gracefully, raising custom exceptions/errors with clear messages.
3. Include fully typed request methods corresponding to the endpoints, mapping request schemas to language-native parameters or data structures.
4. Document the client and its methods with clear docstrings/comments.
5. Provide a short, complete example usage block (e.g. in a main function or script block at the end) showing how to instantiate and call the wrapper.

Return ONLY the raw code. Do not include markdown code block formatting (like ```{language}) or any conversational intro/outro text. Just start directly with the code.
"""
