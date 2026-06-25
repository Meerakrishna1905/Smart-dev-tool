import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from app.services.doc_fetcher import doc_fetcher_service
from app.services.doc_analyzer import doc_analyzer_service
from app.services.usecase_analyzer import usecase_analyzer_service
from app.services.sdk_discovery import sdk_discovery_service
from app.services.wrapper_generator import wrapper_generator_service
from app.models.database import APIDocumentation, Endpoint, SDKRecommendation


@pytest.mark.asyncio
@patch("app.services.doc_fetcher.api_doc_repo.get_by_url")
@patch("app.services.doc_fetcher.crawl_api_docs")
@patch("app.services.doc_fetcher.api_doc_repo.create")
async def test_doc_fetcher_crawls_if_not_exists(
    mock_create, mock_crawl, mock_get_by_url, mock_db
):
    """Test fetcher initiates crawl and saves to database if url does not exist."""
    # Setup mocks
    mock_get_by_url.return_value = None
    mock_crawl.return_value = ("Extracted API", "<html>raw</html>", "processed text")
    
    mock_doc = APIDocumentation(id=1, title="Extracted API", url="https://example.com")
    mock_create.return_value = mock_doc

    from app.config import settings
    # Execute
    res = await doc_fetcher_service.fetch_and_store(mock_db, "https://example.com")
    
    assert res == mock_doc
    mock_crawl.assert_called_once_with("https://example.com", max_depth=settings.CRAWL_MAX_DEPTH, max_pages=settings.CRAWL_MAX_PAGES)
    mock_create.assert_called_once()


@pytest.mark.asyncio
@patch("app.services.doc_analyzer.endpoint_repo.get_by_api_id")
@patch("app.services.doc_analyzer.sdk_repo.get_by_api_id")
@patch("app.services.doc_analyzer.call_llm_json")
@patch("app.services.doc_analyzer.endpoint_repo.create")
@patch("app.services.doc_analyzer.sdk_repo.create")
async def test_doc_analyzer_runs_llm_analysis(
    mock_sdk_create, mock_ep_create, mock_llm, mock_get_sdks, mock_get_eps, mock_db
):
    """Test documentation analyzer uses LLM if endpoints aren't cached."""
    # Setup mocks
    mock_get_eps.return_value = []
    mock_get_sdks.return_value = []
    mock_doc = APIDocumentation(id=1, url="https://example.com", processed_content="Mock doc text")
    
    llm_payload = {
        "title": "Mock API",
        "authentication": "Bearer token in Auth header",
        "endpoints": [
            {
                "path": "/users",
                "method": "POST",
                "description": "Create users",
                "request_schema": {"type": "object"},
                "response_schema": {"type": "object"}
            }
        ],
        "sdk_recommendations": [
            {
                "sdk_name": "mock-sdk",
                "sdk_language": "python",
                "installation_command": "pip install mock-sdk"
            }
        ]
    }
    mock_llm.return_value = llm_payload
    mock_ep = Endpoint(id=101, path="/users", method="POST")
    mock_sdk = SDKRecommendation(id=201, sdk_name="mock-sdk")

    mock_ep_create.return_value = mock_ep
    mock_sdk_create.return_value = mock_sdk

    # Execute
    auth, endpoints, sdks = await doc_analyzer_service.analyze(mock_db, mock_doc)
    
    assert auth == "Bearer token in Auth header"
    assert len(endpoints) == 1
    assert len(sdks) == 1
    mock_llm.assert_called_once()
    mock_ep_create.assert_called_once()
    mock_sdk_create.assert_called_once()


@pytest.mark.asyncio
@patch("app.services.usecase_analyzer.call_llm_json")
async def test_usecase_analyzer_ranks_endpoints(mock_llm):
    """Test usecase analyzer returns ranked endpoints based on relevance."""
    mock_llm.return_value = {
        "recommended_endpoint_ids": [102, 101],
        "rationale": "Test rationales"
    }

    ep1 = Endpoint(id=101, path="/users", method="GET")
    ep2 = Endpoint(id=102, path="/users/create", method="POST")

    res = await usecase_analyzer_service.analyze_relevance([ep1, ep2], "Create a user account")
    
    assert len(res) == 2
    assert res[0].id == 102
    assert res[1].id == 101


@pytest.mark.asyncio
@patch("app.services.sdk_discovery.call_llm_json")
async def test_sdk_discovery_falls_back_to_rest(mock_llm):
    """Test SDK discovery returns REST strategy recommendation if has_sdk is False."""
    mock_llm.return_value = {
        "has_sdk": False
    }

    sdks, strategy = await sdk_discovery_service.discover_and_recommend(
        "Example API", [], "python"
    )
    
    assert len(sdks) == 0
    assert "Direct REST Client" in strategy


@pytest.mark.asyncio
@patch("app.services.wrapper_generator.endpoint_repo.get")
@patch("app.services.wrapper_generator.api_doc_repo.get")
@patch("app.services.wrapper_generator.call_llm_text")
@patch("app.services.wrapper_generator.wrapper_repo.create")
async def test_wrapper_generator_creates_code(
    mock_wrapper_create, mock_call_llm, mock_doc_get, mock_ep_get, mock_db
):
    """Test wrapper generator triggers LLM text completion and stores code in DB."""
    # Setup mocks
    ep1 = Endpoint(id=101, api_id=1, path="/v1/users", method="GET", request_schema=None, response_schema=None)
    mock_ep_get.return_value = ep1
    
    doc = APIDocumentation(id=1, title="Test API", processed_content="Mock doc content")
    mock_doc_get.return_value = doc

    # We patch determination of auth to avoid extra LLM call in testing
    with patch.object(wrapper_generator_service, "_determine_auth_details", return_value="Bearer auth"):
        mock_call_llm.return_value = "```python\n# Generated client code\n```"
        
        # Execute
        code = await wrapper_generator_service.generate(mock_db, "python", [101])
        
        # Verify markdown code block clean up occurred
        assert code == "# Generated client code"
        mock_call_llm.assert_called_once()
        mock_wrapper_create.assert_called_once()
