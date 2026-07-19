
import logging
import requests
from bs4 import BeautifulSoup
import trafilatura
from urllib.parse import urljoin, urlparse
from typing import Set, Tuple,List,Optional
import concurrent.futures

logger = logging.getLogger(__name__)


def is_valid_doc_link(base_url: str, link: str) -> bool:
    """Check if a link belongs to the same domain and is likely a doc page."""
    parsed_base = urlparse(base_url)
    parsed_link = urlparse(link)
    
    # Check domain
    if parsed_link.netloc and parsed_link.netloc != parsed_base.netloc:
        return False
        
    # Check paths and common document file extensions
    path = parsed_link.path.lower()
    if any(path.endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".tar.gz", ".json"]):
        return False
        
    # Exclude logout, login, signup, cart pages
    if any(keyword in path for keyword in ["logout", "login", "signup", "signin", "cart"]):
        return False
        
    # Prioritize docs paths
    doc_keywords = ["doc", "api", "ref", "guide", "dev", "tutorial", "manual"]
    if any(keyword in path for keyword in doc_keywords):
        return True
        
    # Also allow same-directory paths
    base_dir = "/".join(parsed_base.path.split("/")[:-1])
    if path.startswith(base_dir):
        return True
        
    return False


def fetch_page_data(url: str) -> Tuple[Optional[str], Optional[str], Set[str]]:
    """Fetch URL and extract raw HTML, clean text, and sub-links."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    links = set()
    try:
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code != 200:
            logger.warning(f"Failed to fetch {url}: Status {response.status_code}")
            return None, None, links
            
        html_content = response.text
        soup = BeautifulSoup(html_content, "html.parser")
        
        # 1. Extract links first while tree is intact
        for a_tag in soup.find_all("a", href=True):
            absolute_link = urljoin(url, a_tag["href"])
            absolute_link = absolute_link.split("#")[0]
            if is_valid_doc_link(url, absolute_link):
                links.add(absolute_link)
                
        # 2. Decompose boilerplate to clean up content and speed up LLM processing
        import re
        for element in soup(["nav", "footer", "header", "aside", "style", "script", "noscript", "iframe", "svg"]):
            element.decompose()
            
        # Also clean common classes and ids that are likely navigation/footer
        for element in soup.find_all(class_=re.compile(r'sidebar|menu|nav|footer|header|aside|social|login', re.I)):
            element.decompose()
        for element in soup.find_all(id=re.compile(r'sidebar|menu|nav|footer|header|aside|social|login', re.I)):
            element.decompose()
            
        # 3. Clean content using trafilatura on the cleaned HTML
        cleaned_html = str(soup)
        clean_text = trafilatura.extract(cleaned_html, include_comments=False, include_tables=True)
        if not clean_text:
            clean_text = soup.get_text(separator="\n")
            
        # Clean up empty lines
        lines = [line.strip() for line in clean_text.split('\n') if line.strip()]
        clean_text = "\n".join(lines)
            
        return html_content, clean_text, links
    except Exception as e:
        logger.error(f"Error fetching URL {url}: {e}")
        return None, None, links


async def crawl_api_docs(
    start_url: str, max_depth: int = 2, max_pages: int = 15
) -> Tuple[str, str, str]:
    """
    Crawls API documentation starting from start_url.
    Fetches pages at each depth level concurrently to minimize wait times.
    """
    import anyio
    import asyncio
    
    visited: Set[str] = set()
    raw_contents: List[str] = []
    processed_contents: List[str] = []
    api_title = "API Documentation"
    
    logger.info(f"Starting parallel crawl for {start_url} (max_depth={max_depth}, max_pages={max_pages})")
    
    # Track current depth queue of URLs to visit
    current_depth_urls = [start_url]
    depth = 0
    
    while current_depth_urls and len(visited) < max_pages and depth <= max_depth:
        # Filter out already visited URLs
        urls_to_fetch = []
        for url in current_depth_urls:
            if url not in visited:
                urls_to_fetch.append(url)
                
        if not urls_to_fetch:
            break
            
        # Limit to the remaining allowance of max_pages
        remaining_allowance = max_pages - len(visited)
        urls_to_fetch = urls_to_fetch[:remaining_allowance]
        
        logger.info(f"Depth {depth}: Fetching {len(urls_to_fetch)} pages concurrently: {urls_to_fetch}")
        
        # Run fetches in parallel using asyncio.gather + anyio.to_thread
        tasks = [anyio.to_thread.run_sync(fetch_page_data, url) for url in urls_to_fetch]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        next_depth_urls = []
        for url, res in zip(urls_to_fetch, results):
            visited.add(url)
            if isinstance(res, Exception):
                logger.error(f"Failed to fetch {url} in parallel crawl: {res}")
                continue
                
            html, clean, sub_links = res
            if html and clean:
                raw_contents.append(f"<!-- Page Source: {url} -->\n{html}")
                processed_contents.append(f"--- Document URL: {url} ---\n{clean}")
                
                # Title extraction from start URL
                if url == start_url:
                    try:
                        soup = BeautifulSoup(html, "html.parser")
                        title_tag = soup.find("title")
                        if title_tag and title_tag.text:
                            api_title = title_tag.text.strip()
                        else:
                            h1_tag = soup.find("h1")
                            if h1_tag:
                                api_title = h1_tag.text.strip()
                    except Exception:
                        pass
                
                # Gather sub-links for the next depth
                for link in sub_links:
                    if link not in visited and link not in next_depth_urls and link not in current_depth_urls:
                        next_depth_urls.append(link)
                        
        current_depth_urls = next_depth_urls
        depth += 1
        
    logger.info(f"Crawl completed. Visited {len(visited)} pages.")
    return (
        api_title,
        "\n\n".join(raw_contents),
        "\n\n".join(processed_contents)
    )
