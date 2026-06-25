import logging
from typing import Optional, Dict, Any, List
import json
import re
from openai import AsyncOpenAI
from app.config import settings

logger = logging.getLogger(__name__)


def get_llm_client() -> AsyncOpenAI:
    """Initialize AsyncOpenAI client with API key and optional base URL."""
    kwargs = {}
    if settings.OPENAI_BASE_URL:
        kwargs["base_url"] = settings.OPENAI_BASE_URL
    return AsyncOpenAI(api_key=settings.OPENAI_API_KEY, **kwargs)


def is_mock_mode() -> bool:
    """Check if we should run in local sandbox mode without hitting OpenAI API."""
    key = settings.OPENAI_API_KEY.lower()
    return (
        not key
        or "your-api-key" in key
        or "placeholder" in key
        or "mock" in key
    )


def to_camel_case(snake_str: str) -> str:
    components = snake_str.split('_')
    return components[0] + ''.join(x.title() for x in components[1:])


def to_pascal_case(snake_str: str) -> str:
    components = snake_str.split('_')
    return ''.join(x.title() for x in components)


def path_to_method_name(path: str, method: str) -> str:
    # Remove leading/trailing slashes and split
    parts = [p for p in path.strip('/').split('/') if p]
    if not parts:
        return "root_request"
        
    # Find path params like {id}
    clean_parts = []
    has_id = False
    for p in parts:
        if p.startswith('{') and p.endswith('}'):
            has_id = True
        else:
            clean_parts.append(p.lower().replace('-', '_'))
            
    # Remove versions like v1, v2
    if clean_parts and re.match(r'^v[0-9]+$', clean_parts[0]):
        clean_parts.pop(0)
        
    resource = "_".join(clean_parts) if clean_parts else "resource"
    # Singularize if ends with 's' and has_id is True
    if has_id and resource.endswith('s') and len(resource) > 1:
        resource = resource[:-1]
    
    # Map method to action
    method_upper = method.upper()
    if method_upper == "GET":
        if has_id:
            return f"get_{resource}"
        else:
            return f"list_{resource}" if resource.endswith('s') else f"get_{resource}"
    elif method_upper == "POST":
        return f"create_{resource}" if not resource.endswith('s') else f"create_{resource[:-1]}"
    elif method_upper in ["PUT", "PATCH"]:
        return f"update_{resource}"
    elif method_upper == "DELETE":
        return f"delete_{resource}"
        
    return f"{method_upper.lower()}_{resource}"


def extract_endpoints_heuristically(text: str) -> List[Dict[str, Any]]:
    # Match paths like /v1/customers or /api/v2/rides or /customers/{id}
    # Avoid matching single slashes / or paths with extensions like /logo.png
    path_pattern = re.compile(r'(?<![a-zA-Z0-9_])(/[a-zA-Z0-9_\-\{\}]+(?:/[a-zA-Z0-9_\-\{\}]+)+)(?![a-zA-Z0-9_\-\.])')
    matches = path_pattern.findall(text)
    
    # De-duplicate paths while preserving order
    seen_paths = set()
    paths = []
    for p in matches:
        if any(ext in p.lower() for ext in ['.png', '.jpg', '.jpeg', '.gif', '.css', '.js', '.html', '.json', '.zip']):
            continue
        p_clean = p.strip()
        if p_clean not in seen_paths and len(p_clean) > 2:
            seen_paths.add(p_clean)
            paths.append(p_clean)
            
    if not paths:
        simple_path_pattern = re.compile(r'(?<![a-zA-Z0-9_])(/[a-zA-Z0-9_\-\{\}]+)(?![a-zA-Z0-9_\-\.])')
        simple_matches = simple_path_pattern.findall(text)
        for p in simple_matches:
            if p == '/' or any(ext in p.lower() for ext in ['.png', '.jpg', '.jpeg', '.gif', '.css', '.js', '.html', '.json', '.zip']):
                continue
            p_clean = p.strip()
            if p_clean not in seen_paths and len(p_clean) > 2:
                seen_paths.add(p_clean)
                paths.append(p_clean)

    endpoints = []
    text_lower = text.lower()
    
    # Fallback if no paths found
    if not paths:
        if "transit" in text_lower or "ride" in text_lower or "bus" in text_lower or "metro" in text_lower:
            paths = ["/v1/routes", "/v1/trips", "/v1/bookings"]
        elif "payment" in text_lower or "charge" in text_lower or "invoice" in text_lower:
            paths = ["/v1/charges", "/v1/invoices", "/v1/customers"]
        elif "user" in text_lower or "profile" in text_lower:
            paths = ["/v1/users", "/v1/profiles"]
        else:
            paths = ["/v1/resource", "/v1/resource/{id}"]

    for path in paths[:6]:
        pos = text.find(path)
        method = "GET"
        description = f"Endpoint for managing {path.split('/')[-1] or 'resources'}."
        
        if pos != -1:
            snippet = text[max(0, pos-100):min(len(text), pos+150)].upper()
            for m in ["POST", "PUT", "DELETE", "PATCH", "GET"]:
                if m in snippet:
                    method = m
                    break
            
            snippet_desc = text[pos:pos+200].replace('\n', ' ').strip()
            if len(snippet_desc) > 30:
                description = snippet_desc[:120] + "..."
        
        path_last_segment = path.split('/')[-1].replace('{', '').replace('}', '')
        resource_name = path_last_segment or "resource"
        
        request_schema = None
        if method in ["POST", "PUT", "PATCH"]:
            request_schema = {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": f"Name of the {resource_name}"},
                    "description": {"type": "string", "description": f"Description of the {resource_name}"}
                },
                "required": ["name"]
            }
            if "transit" in text_lower or "ride" in text_lower:
                if "booking" in path.lower() or "trip" in path.lower():
                    request_schema["properties"] = {
                        "route_id": {"type": "string", "description": "ID of the transit route"},
                        "passenger_name": {"type": "string", "description": "Name of the passenger"},
                        "seats": {"type": "integer", "description": "Number of seats to book"}
                    }
                    request_schema["required"] = ["route_id", "passenger_name"]
            elif "payment" in text_lower or "charge" in text_lower:
                request_schema["properties"] = {
                    "amount": {"type": "integer", "description": "Amount in cents"},
                    "currency": {"type": "string", "description": "3-letter currency code"},
                    "customer_id": {"type": "string", "description": "Customer identifier"}
                }
                request_schema["required"] = ["amount", "currency"]
        
        response_schema = {
            "type": "object",
            "properties": {
                "id": {"type": "string", "description": f"Unique identifier for the {resource_name}"},
                "status": {"type": "string", "description": "Status of the request"},
                "created_at": {"type": "string", "description": "Timestamp when created"}
            }
        }
        
        endpoints.append({
            "path": path,
            "method": method,
            "description": description,
            "request_schema": request_schema,
            "response_schema": response_schema
        })
        
    return endpoints


def extract_title_heuristically(text: str) -> str:
    text_lower = text.lower()
    if "stripe" in text_lower:
        return "Stripe Payments & Customers API"
    if "transit" in text_lower or "obscure-transit" in text_lower or "obscure transit" in text_lower:
        return "Obscure Transit API"
    if "slack" in text_lower:
        return "Slack Web API"
    if "github" in text_lower:
        return "GitHub REST API"
    if "twitter" in text_lower or "x.com" in text_lower:
        return "X (Twitter) API"
    if "spotify" in text_lower:
        return "Spotify Web API"
    if "google" in text_lower:
        return "Google API"
        
    # Fallback: scan first few non-empty lines for something that looks like a title
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    for line in lines[:5]:
        if len(line) < 50 and any(w in line.lower() for w in ["api", "documentation", "developer", "service", "title"]):
            clean_line = line
            for prefix in ["title:", "api title:", "api name:"]:
                if clean_line.lower().startswith(prefix):
                    clean_line = clean_line[len(prefix):].strip()
            return clean_line
            
    return "Dynamic API Documentation"


def extract_auth_heuristically(text: str) -> str:
    text_lower = text.lower()
    if "bearer" in text_lower:
        return "Bearer Token via 'Authorization: Bearer <token>' header [SANDBOX FALLBACK]"
    if "apikey" in text_lower or "api_key" in text_lower or "api-key" in text_lower:
        return "API Key via query parameter or header [SANDBOX FALLBACK]"
    if "basic" in text_lower and "auth" in text_lower:
        return "Basic Authentication using base64-encoded credentials [SANDBOX FALLBACK]"
    if "oauth" in text_lower or "token" in text_lower:
        return "OAuth 2.0 Access Token [SANDBOX FALLBACK]"
    return "Bearer Token or API Key Authentication [SANDBOX FALLBACK]"


def extract_sdk_recommendations_heuristically(text: str, title: str) -> List[Dict[str, Any]]:
    text_lower = text.lower()
    sdks = []
    clean_title_slug = title.lower().replace("api", "").replace(" ", "-").strip(" -")
    if not clean_title_slug:
        clean_title_slug = "custom-api"
    
    if "python" in text_lower:
        sdks.append({
            "sdk_name": f"{clean_title_slug}-python",
            "sdk_language": "python",
            "installation_command": f"pip install {clean_title_slug}"
        })
    if "javascript" in text_lower or "node" in text_lower or "typescript" in text_lower:
        sdks.append({
            "sdk_name": f"{clean_title_slug}-node",
            "sdk_language": "javascript",
            "installation_command": f"npm install {clean_title_slug}"
        })
        
    if not sdks:
        sdks.append({
            "sdk_name": f"{clean_title_slug}-python",
            "sdk_language": "python",
            "installation_command": f"pip install {clean_title_slug}"
        })
    return sdks


def generate_python_wrapper(endpoints: List[Dict[str, Any]], auth_method: str) -> str:
    methods_code = []
    for ep in endpoints:
        path = ep["path"]
        method = ep["method"]
        desc = ep["description"]
        
        path_params = re.findall(r'\{([a-zA-Z0-9_]+)\}', path)
        method_name = path_to_method_name(path, method)
        
        args = ["self"]
        for p in path_params:
            args.append(p)
            
        if method in ["POST", "PUT", "PATCH"]:
            args.append("data: dict = None")
            
        args_str = ", ".join(args)
        
        py_path = path
        py_path_formatted = f'f"{py_path}"' if path_params else f'"{py_path}"'
        
        code = f'    def {method_name}({args_str}) -> dict:\n'
        code += f'        """{desc}"""\n'
        if method in ["POST", "PUT", "PATCH"]:
            code += f'        return self._request("{method}", {py_path_formatted}, json_data=data)\n'
        else:
            code += f'        return self._request("{method}", {py_path_formatted})\n'
        methods_code.append(code)
        
    methods_joined = "\n".join(methods_code)
    
    example_calls = []
    client_init = 'client = APIClient(api_key="your_api_key_here")'
    for ep in endpoints[:2]:
        method_name = path_to_method_name(ep["path"], ep["method"])
        path_params = re.findall(r'\{([a-zA-Z0-9_]+)\}', ep["path"])
        call_args = []
        for p in path_params:
            call_args.append('"123"')
        if ep["method"] in ["POST", "PUT", "PATCH"]:
            call_args.append('{"name": "Test Resource"}')
        call_args_str = ", ".join(call_args)
        example_calls.append(f'    # {ep["description"]}\n    response = client.{method_name}({call_args_str})\n    print(response)')
    example_calls_str = "\n\n".join(example_calls)

    return f'''import requests

class APIClient:
    """
    Client Wrapper for API requests.
    Supports: {auth_method}
    """
    def __init__(self, api_key: str, base_url: str = "https://api.example.com"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.headers = {{
            "Authorization": f"Bearer {{self.api_key}}",
            "Content-Type": "application/json"
        }}

    def _request(self, method: str, path: str, json_data: dict = None) -> dict:
        url = f"{{self.base_url}}{{path}}"
        response = requests.request(method, url, headers=self.headers, json=json_data)
        if response.status_code >= 400:
            raise Exception(f"API Error [{{response.status_code}}]: {{response.text}}")
        return response.json()

{methods_joined}

# Example Usage:
if __name__ == "__main__":
    {client_init}
{example_calls_str}
'''


def generate_js_ts_wrapper(endpoints: List[Dict[str, Any]], auth_method: str) -> str:
    methods_code = []
    for ep in endpoints:
        path = ep["path"]
        method = ep["method"]
        desc = ep["description"]
        
        path_params = re.findall(r'\{([a-zA-Z0-9_]+)\}', path)
        method_name_camel = to_camel_case(path_to_method_name(path, method))
        
        args = []
        for p in path_params:
            args.append(f"{p}: string")
        if method in ["POST", "PUT", "PATCH"]:
            args.append("data?: any")
            
        args_str = ", ".join(args)
        
        js_path = path
        for p in path_params:
            js_path = js_path.replace(f"{{{p}}}", f"${{{p}}}")
        js_path_formatted = f'`{js_path}`' if path_params else f'"{js_path}"'
        
        code = f'  // {desc}\n'
        code += f'  async {method_name_camel}({args_str}) {{\n'
        if method in ["POST", "PUT", "PATCH"]:
            code += f'    return this.request("{method}", {js_path_formatted}, data);\n'
        else:
            code += f'    return this.request("{method}", {js_path_formatted});\n'
        code += '  }\n'
        methods_code.append(code)
        
    methods_joined = "\n".join(methods_code)
    
    example_calls = []
    for ep in endpoints[:2]:
        method_name_camel = to_camel_case(path_to_method_name(ep["path"], ep["method"]))
        path_params = re.findall(r'\{([a-zA-Z0-9_]+)\}', ep["path"])
        call_args = []
        for p in path_params:
            call_args.append('"123"')
        if ep["method"] in ["POST", "PUT", "PATCH"]:
            call_args.append('{ name: "Test Resource" }')
        call_args_str = ", ".join(call_args)
        example_calls.append(f'  // {ep["description"]}\n  const response = await client.{method_name_camel}({call_args_str});\n  console.log(response);')
    example_calls_str = "\n\n".join(example_calls)

    return f'''import axios from 'axios';

export class APIClient {{
  private apiKey: string;
  private baseUrl: string;

  constructor(apiKey: string, baseUrl: string = "https://api.example.com") {{
    this.apiKey = apiKey;
    this.baseUrl = baseUrl.replace(/\\/$/, "");
  }}

  private async request(method: string, path: string, data?: any) {{
    const url = `${{this.baseUrl}}${{path}}`;
    try {{
      const response = await axios({{
        method,
        url,
        data,
        headers: {{
          'Authorization': `Bearer ${{this.apiKey}}`,
          'Content-Type': 'application/json'
        }}
      }});
      return response.data;
    }} catch (error: any) {{
      const errorMsg = error.response?.data?.message || error.message;
      throw new Error(`API Error: ${{errorMsg}}`);
    }}
  }}

{methods_joined}
}}

// Example Usage:
// (async () => {{
//   const client = new APIClient("your_api_key_here");
// {example_calls_str}
// }})();
'''


def generate_go_wrapper(endpoints: List[Dict[str, Any]], auth_method: str) -> str:
    methods_code = []
    for ep in endpoints:
        path = ep["path"]
        method = ep["method"]
        desc = ep["description"]
        
        path_params = re.findall(r'\{([a-zA-Z0-9_]+)\}', path)
        method_name_pascal = to_pascal_case(path_to_method_name(path, method))
        
        args = []
        for p in path_params:
            args.append(f"{p} string")
        if method in ["POST", "PUT", "PATCH"]:
            args.append("body interface{}")
            
        args_str = ", ".join(args)
        
        if path_params:
            go_path = path
            for p in path_params:
                go_path = go_path.replace(f"{{{p}}}", "%s")
            go_path_formatted = f'fmt.Sprintf("{go_path}", {", ".join(path_params)})'
        else:
            go_path_formatted = f'"{path}"'
            
        code = f'// {method_name_pascal} does: {desc}\n'
        if method in ["POST", "PUT", "PATCH"]:
            code += f'func (c *Client) {method_name_pascal}({args_str}) (map[string]interface{{}}, error) {{\n'
            code += f'	return c.request("{method}", {go_path_formatted}, body)\n'
        else:
            code += f'func (c *Client) {method_name_pascal}({args_str}) (map[string]interface{{}}, error) {{\n'
            code += f'	return c.request("{method}", {go_path_formatted}, nil)\n'
        code += '}\n'
        methods_code.append(code)
        
    methods_joined = "\n".join(methods_code)
    
    return f'''package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"net/http"
	"strings"
	"io"
)

type Client struct {{
	APIKey  string
	BaseURL string
}}

func NewClient(apiKey string, baseURL string) *Client {{
	return &Client{{
		APIKey:  apiKey,
		BaseURL: strings.TrimRight(baseURL, "/"),
	}}
}}

func (c *Client) request(method, path string, body interface{{}}) (map[string]interface{{}}, error) {{
	var bodyReader io.Reader
	if body != nil {{
		jsonBytes, err := json.Marshal(body)
		if err != nil {{
			return nil, err
		}}
		bodyReader = bytes.NewReader(jsonBytes)
	}}

	req, err := http.NewRequest(method, c.BaseURL+path, bodyReader)
	if err != nil {{
		return nil, err
	}}

	req.Header.Set("Authorization", "Bearer "+c.APIKey)
	req.Header.Set("Content-Type", "application/json")

	resp, err := http.DefaultClient.Do(req)
	if err != nil {{
		return nil, err
	}}
	defer resp.Body.Close()

	if resp.StatusCode >= 400 {{
		return nil, fmt.Errorf("API Error status: %d", resp.StatusCode)
	}}

	var result map[string]interface{{}}
	if err := json.NewDecoder(resp.Body).Decode(&result); err != nil {{
		return nil, err
	}}

	return result, nil
}}

{methods_joined}
'''


def generate_java_wrapper(endpoints: List[Dict[str, Any]], auth_method: str) -> str:
    methods_code = []
    for ep in endpoints:
        path = ep["path"]
        method = ep["method"]
        desc = ep["description"]
        
        path_params = re.findall(r'\{([a-zA-Z0-9_]+)\}', path)
        method_name_camel = to_camel_case(path_to_method_name(path, method))
        
        args = []
        for p in path_params:
            args.append(f"String {p}")
        if method in ["POST", "PUT", "PATCH"]:
            args.append("Map<String, Object> body")
            
        args_str = ", ".join(args)
        
        if path_params:
            java_path = path
            for p in path_params:
                java_path = java_path.replace(f"{{{p}}}", "%s")
            java_path_formatted = f'String.format("{java_path}", {", ".join(path_params)})'
        else:
            java_path_formatted = f'"{path}"'
            
        code = f'    /**\n     * {desc}\n     */\n'
        if method in ["POST", "PUT", "PATCH"]:
            code += f'    public Map<String, Object> {method_name_camel}({args_str}) throws Exception {{\n'
            code += f'        return this.request("{method}", {java_path_formatted}, body);\n'
        else:
            code += f'    public Map<String, Object> {method_name_camel}({args_str}) throws Exception {{\n'
            code += f'        return this.request("{method}", {java_path_formatted}, null);\n'
        code += '    }\n'
        methods_code.append(code)
        
    methods_joined = "\n".join(methods_code)
    
    return f'''import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.Map;
import com.fasterxml.jackson.databind.ObjectMapper;

public class APIClient {{
    private final String apiKey;
    private final String baseUrl;
    private final HttpClient httpClient;
    private final ObjectMapper objectMapper;

    public APIClient(String apiKey, String baseUrl) {{
        this.apiKey = apiKey;
        this.baseUrl = baseUrl.endsWith("/") ? baseUrl.substring(0, baseUrl.length() - 1) : baseUrl;
        this.httpClient = HttpClient.newHttpClient();
        this.objectMapper = new ObjectMapper();
    }}

    private Map<String, Object> request(String method, String path, Map<String, Object> body) throws Exception {{
        String url = this.baseUrl + path;
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create(url))
                .header("Authorization", "Bearer " + this.apiKey)
                .header("Content-Type", "application/json");

        if (body != null) {{
            String json = objectMapper.writeValueAsString(body);
            builder.method(method, HttpRequest.BodyPublishers.ofString(json));
        }} else {{
            builder.method(method, HttpRequest.BodyPublishers.noBody());
        }}

        HttpResponse<String> response = httpClient.send(builder.build(), HttpResponse.BodyHandlers.ofString());
        if (response.statusCode() >= 400) {{
            throw new RuntimeException("API Error [" + response.statusCode() + "]: " + response.body());
        }}

        return objectMapper.readValue(response.body(), Map.class);
    }}

{methods_joined}
}}
'''


def generate_dynamic_mock_wrapper(language: str, endpoints: List[Dict[str, Any]], auth_method: str) -> str:
    lang_lower = language.lower()
    if lang_lower == "python":
        return generate_python_wrapper(endpoints, auth_method)
    elif lang_lower in ["javascript", "typescript"]:
        return generate_js_ts_wrapper(endpoints, auth_method)
    elif lang_lower == "go":
        return generate_go_wrapper(endpoints, auth_method)
    elif lang_lower == "java":
        return generate_java_wrapper(endpoints, auth_method)
    return generate_python_wrapper(endpoints, auth_method)


def handle_sandbox_json(prompt: str) -> Dict[str, Any]:
    """Generates mock JSON responses for document analysis, ranking, and discovery."""
    prompt_lower = prompt.lower()
    
    # Check if this is the usecase ranking prompt
    if "recommended_endpoint_ids" in prompt_lower or "rank" in prompt_lower or "usecase" in prompt_lower or "use_case" in prompt_lower:
        ids = [int(x) for x in re.findall(r'(?:ID|id|Id)[:\s\-]+(\d+)', prompt)]
        if not ids:
            ids = [int(x) for x in re.findall(r'\b(\d+)\b', prompt)]
        unique_ids = sorted(list(set(ids)))
        recommended = unique_ids[:3] if unique_ids else [1]
        return {
            "recommended_endpoint_ids": recommended,
            "rationale": f"To satisfy your usecase, we recommend using endpoint(s) {', '.join(map(str, recommended))} which align with your request."
        }

    # Check if this is the SDK Discovery search
    if "has_sdk" in prompt_lower:
        title = "custom-api"
        for term in ["stripe", "slack", "github", "transit"]:
            if term in prompt_lower:
                title = term
                break
        return {
            "has_sdk": True,
            "sdk_name": f"{title}-official",
            "installation_command": f"npm install {title}-official"
        }

    doc_text = prompt
    idx = prompt_lower.find("api documentation text:")
    if idx != -1:
        doc_text = prompt[idx + len("api documentation text:"):].strip(" -\n\r")

    title = extract_title_heuristically(doc_text)
    auth = extract_auth_heuristically(doc_text)
    endpoints = extract_endpoints_heuristically(doc_text)
    sdks = extract_sdk_recommendations_heuristically(doc_text, title)

    return {
        "title": title,
        "authentication": auth,
        "endpoints": endpoints,
        "sdk_recommendations": sdks
    }


def handle_sandbox_text(prompt: str) -> str:
    """Generates mock text/code responses for client wrappers."""
    prompt_lower = prompt.lower()
    
    if "wrapper" in prompt_lower or "client" in prompt_lower or "generate" in prompt_lower:
        lang = "python"
        for l in ["javascript", "typescript", "go", "java"]:
            if l in prompt_lower:
                lang = l
                break
        
        # Scan line by line to extract endpoints
        endpoints = []
        current_ep = {}
        for line in prompt.split("\n"):
            line_strip = line.strip()
            if line_strip.lower().startswith("path:"):
                # Save previous endpoint if complete
                if current_ep.get("path"):
                    endpoints.append(current_ep)
                    current_ep = {}
                current_ep["path"] = line_strip[5:].strip()
            elif line_strip.lower().startswith("method:"):
                current_ep["method"] = line_strip[7:].strip().upper()
            elif line_strip.lower().startswith("description:"):
                current_ep["description"] = line_strip[12:].strip()
        
        if current_ep.get("path"):
            endpoints.append(current_ep)
            
        if not endpoints:
            endpoints = [
                {"path": "/v1/resource", "method": "GET", "description": "Retrieve resource details"},
                {"path": "/v1/resource", "method": "POST", "description": "Create a new resource"}
            ]
            
        auth_method = "Bearer Token"
        if "bearer" in prompt_lower:
            auth_method = "Bearer Token"
        elif "apikey" in prompt_lower or "api_key" in prompt_lower or "api-key" in prompt_lower:
            auth_method = "API Key"
        elif "basic" in prompt_lower:
            auth_method = "Basic Auth"
            
        return generate_dynamic_mock_wrapper(lang, endpoints, auth_method)
        
    if "auth" in prompt_lower or "authentication" in prompt_lower:
        return "Authenticate requests using a Bearer token supplied in the 'Authorization: Bearer <key>' request header."
        
    return "Mock response details."


async def call_llm_json(prompt: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
    """Call LLM and return parsed JSON. Falls back to mock sandbox if key is exhausted."""
    if is_mock_mode():
        logger.info("[SANDBOX] Intercepting JSON LLM call and supplying mock data.")
        return handle_sandbox_json(prompt)

    try:
        client = get_llm_client()
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL_NAME,
            messages=messages,
            response_format={"type": "json_object"} if "json" in prompt.lower() else None,
            temperature=0.1
        )
        content = response.choices[0].message.content
        if not content:
            raise ValueError("Empty response received from LLM")
            
        content_clean = content.strip()
        if content_clean.startswith("```"):
            content_clean = re.sub(r"^```(?:json)?\n", "", content_clean)
            content_clean = re.sub(r"\n```$", "", content_clean)
            content_clean = content_clean.strip()
            
        return json.loads(content_clean)
    except Exception as e:
        # Check if rate limit / quota / overload error occurred
        err_str = str(e).lower()
        if any(term in err_str for term in ["429", "503", "500", "quota", "exhausted", "limit", "demand", "unavailable", "overload"]):
            logger.warning(f"[SANDBOX FALLBACK] Live LLM failed (quota/overload). Falling back: {e}")
            return handle_sandbox_json(prompt)
        raise e


async def call_llm_text(prompt: str, system_prompt: Optional[str] = None) -> str:
    """Call LLM and return raw text. Falls back to mock sandbox if key is exhausted."""
    if is_mock_mode():
        logger.info("[SANDBOX] Intercepting Text LLM call and supplying mock wrapper.")
        return handle_sandbox_text(prompt)

    try:
        client = get_llm_client()
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL_NAME,
            messages=messages,
            temperature=0.2
        )
        return response.choices[0].message.content or ""
    except Exception as e:
        # Check if rate limit / quota / overload error occurred
        err_str = str(e).lower()
        if any(term in err_str for term in ["429", "503", "500", "quota", "exhausted", "limit", "demand", "unavailable", "overload"]):
            logger.warning(f"[SANDBOX FALLBACK] Live LLM failed (quota/overload). Falling back: {e}")
            return handle_sandbox_text(prompt)
        raise e
