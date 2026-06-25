import pytest
from app.services.llm import handle_sandbox_json, handle_sandbox_text

def test_handle_sandbox_json_transit():
    prompt = """
    API Documentation Text:
    ---
    Welcome to the Obscure Transit API.
    Authenticate using Bearer token.
    Here are the endpoints:
    GET /v1/routes - List all available routes
    POST /v1/bookings - Book a ticket
    ---
    """
    
    result = handle_sandbox_json(prompt)
    
    assert "Obscure Transit API" in result["title"]
    assert "Bearer" in result["authentication"]
    
    endpoints = result["endpoints"]
    assert len(endpoints) >= 2
    paths = [ep["path"] for ep in endpoints]
    assert "/v1/routes" in paths
    assert "/v1/bookings" in paths
    
    sdks = result["sdk_recommendations"]
    assert len(sdks) > 0
    assert "obscure-transit" in sdks[0]["sdk_name"]


def test_handle_sandbox_json_usecase():
    prompt = """
    Rank endpoints for the user request:
    ID: 101 - GET /v1/routes
    ID: 102 - POST /v1/bookings
    """
    
    result = handle_sandbox_json(prompt)
    assert 101 in result["recommended_endpoint_ids"]
    assert 102 in result["recommended_endpoint_ids"]


def test_handle_sandbox_text_wrapper():
    prompt = """
    Generate client wrapper in Python.
    Endpoints:
    Path: /v1/routes
    Method: GET
    Description: Retrieve all routes
    ---
    Path: /v1/bookings
    Method: POST
    Description: Book a new ticket
    ---
    Authentication Details: Bearer Auth
    """
    
    result = handle_sandbox_text(prompt)
    
    assert "class APIClient" in result
    assert "def list_routes" in result
    assert "def create_booking" in result
    assert "Authorization" in result


from unittest.mock import patch, MagicMock, AsyncMock

@pytest.mark.asyncio
@patch("app.services.llm.get_llm_client")
async def test_call_llm_json_503_fallback(mock_get_client):
    from app.services.llm import call_llm_json
    # Configure mock to raise a 503 exception
    mock_chat = MagicMock()
    mock_chat.completions.create = AsyncMock(side_effect=Exception("Error code: 503 - UNAVAILABLE"))
    mock_client = MagicMock()
    mock_client.chat = mock_chat
    mock_get_client.return_value = mock_client
    
    prompt = "api documentation text:\n---\nTitle: Test API\n---"
    result = await call_llm_json(prompt)
    assert result["title"] == "Test API"


@pytest.mark.asyncio
@patch("app.services.llm.get_llm_client")
async def test_call_llm_text_503_fallback(mock_get_client):
    from app.services.llm import call_llm_text
    mock_chat = MagicMock()
    mock_chat.completions.create = AsyncMock(side_effect=Exception("Error code: 503 - UNAVAILABLE"))
    mock_client = MagicMock()
    mock_client.chat = mock_chat
    mock_get_client.return_value = mock_client
    
    prompt = "Generate wrapper client in python"
    result = await call_llm_text(prompt)
    assert "class APIClient" in result
