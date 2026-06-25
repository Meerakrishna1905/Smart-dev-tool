import logging
from sqlalchemy.ext.asyncio import AsyncSession
from app.crawlers.crawler import crawl_api_docs
from app.models.database import APIDocumentation
from app.repositories.api_doc import api_doc_repo
from app.config import settings

logger = logging.getLogger(__name__)


class DocFetcherService:
    async def fetch_and_store(self, db: AsyncSession, url: str) -> APIDocumentation:
        """
        Checks database for existing documentation record. If not found, crawls
        the URL and creates a new database record.
        """
        # Clean URL (strip query parameters/hashes for consistency)
        cleaned_url = url.split("?")[0].split("#")[0].rstrip("/")
        
        existing_doc = await api_doc_repo.get_by_url(db, cleaned_url)
        if existing_doc:
            logger.info(f"Documentation for URL {cleaned_url} already exists in DB.")
            return existing_doc

        logger.info(f"Documentation for URL {cleaned_url} not found in DB. Starting crawl...")
        title, raw_content, processed_content = await crawl_api_docs(
            cleaned_url,
            max_depth=settings.CRAWL_MAX_DEPTH,
            max_pages=settings.CRAWL_MAX_PAGES
        )

        obj_in = {
            "url": cleaned_url,
            "title": title,
            "raw_content": raw_content,
            "processed_content": processed_content
        }
        
        doc = await api_doc_repo.create(db, obj_in=obj_in)
        logger.info(f"Successfully crawled and saved documentation for {cleaned_url} (ID: {doc.id})")
        return doc


doc_fetcher_service = DocFetcherService()
