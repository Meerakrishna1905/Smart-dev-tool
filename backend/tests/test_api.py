import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from fastapi import status


def test_health_check(client):
    """Test health check route."""
    response = client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "healthy"


@patch("app.api.endpoints.analyze.doc_fetcher_service.fetch_and_store")
@patch("app.api.endpoints.analyze.doc_analyzer_service.analyze")
@patch("app.api.endpoints.analyze.usecase_analyzer_service.analyze_relevance")
def test_analyze_endpoint(
    mock_relevance, mock_analyze, mock_fetch, client
):
    """Test POST /analyze endpoint."""
    # Setup mocks
    mock_doc = AsyncMock()
    mock_doc.id = 1
    mock_doc.title = "Test API"
    mock_doc.url = "https://example.com/docs"
    mock_fetch.return_value = mock_doc

    mock_ep = MagicMock()
    mock_ep.id = 101
    mock_ep.path = "/users"
    mock_ep.method = "GET"
    mock_ep.description = "Get users list"
    mock_ep.request_schema = None
    mock_ep.response_schema = None

    mock_sdk = MagicMock()
    mock_sdk.id = 201
    mock_sdk.sdk_name = "test-sdk"
    mock_sdk.sdk_language = "python"
    mock_sdk.installation_command = "pip install test-sdk"

    mock_analyze.return_value = (
        "Bearer Token",
        [mock_ep],
        [mock_sdk]
    )
    mock_relevance.return_value = [mock_ep]

    # Run request
    payload = {
        "doc_url": "https://example.com/docs",
        "use_case": "List users"
    }
    response = client.post("/analyze", json=payload)
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["api_id"] == 1
    assert data["title"] == "Test API"
    assert data["authentication"] == "Bearer Token"
    assert len(data["endpoints"]) == 1
    assert data["endpoints"][0]["path"] == "/users"
    assert len(data["recommended_endpoints"]) == 1
    assert len(data["sdk_recommendations"]) == 1
    assert data["sdk_recommendations"][0]["sdk_name"] == "test-sdk"


@patch("app.api.endpoints.wrapper.wrapper_generator_service.generate")
def test_generate_wrapper_endpoint(mock_generate, client):
    """Test POST /generate-wrapper endpoint."""
    mock_generate.return_value = "class APIClient: pass"

    payload = {
        "language": "python",
        "endpoint_ids": [101]
    }
    response = client.post("/generate-wrapper", json=payload)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "generated_code" in data
    assert data["generated_code"] == "class APIClient: pass"


@patch("app.api.endpoints.history.api_doc_repo.get_history")
def test_history_endpoint(mock_get_history, client):
    """Test GET /history endpoint."""
    mock_doc = MagicMock()
    mock_doc.id = 1
    mock_doc.url = "https://example.com/docs"
    mock_doc.title = "Test API"
    mock_doc.created_at = "2026-06-24T09:00:00"
    mock_doc.endpoints = [1, 2, 3] # mock list length

    mock_get_history.return_value = [mock_doc]

    response = client.get("/history")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == 1
    assert data[0]["url"] == "https://example.com/docs"
    assert data[0]["endpoints_count"] == 3


@patch("app.api.endpoints.wrapper.wrapper_repo.get")
def test_get_wrapper_detail(mock_get, client):
    """Test GET /wrapper/{id} endpoint."""
    mock_wrapper = MagicMock()
    mock_wrapper.id = 12
    mock_wrapper.api_id = 1
    mock_wrapper.language = "python"
    mock_wrapper.generated_code = "print('hello')"
    mock_wrapper.created_at = "2026-06-24T09:00:00"

    mock_get.return_value = mock_wrapper

    response = client.get("/wrapper/12")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == 12
    assert data["language"] == "python"
    assert data["generated_code"] == "print('hello')"
