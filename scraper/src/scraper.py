"""
Main Scraper Interface

This module provides a simple, single-function interface for web scraping.
It's designed to be scalable and can be called multiple times efficiently.

Usage:
    from scraper.src.scraper import scrape_url
    
    # Simple usage
    result = await scrape_url("https://example.com")
    
    # With options
    result = await scrape_url(
        "https://example.com",
        method="playwright",
        timeout=30,
        wait_for_selector=".content"
    )
"""

import asyncio
from typing import Optional, Dict, Any, Union
from .models import ScrapingRequest, ScrapingResult, ScrapingOptions, ScrapingMethod
from .scraper_engine import ScraperEngine


# Global scraper instance for reuse
_scraper_engine: Optional[ScraperEngine] = None


def get_scraper_engine() -> ScraperEngine:
    """Get or create the global scraper engine instance"""
    global _scraper_engine
    if _scraper_engine is None:
        _scraper_engine = ScraperEngine()
    return _scraper_engine


async def scrape_url(
    url: str,
    method: str = "playwright",
    timeout: int = 30,
    wait_for_selector: Optional[str] = None,
    wait_time: float = 2.0,
    javascript_enabled: bool = True,
    user_agent: Optional[str] = None,
    headers: Optional[Dict[str, str]] = None,
    cookies: Optional[Dict[str, str]] = None,
    viewport_width: int = 1920,
    viewport_height: int = 1080
) -> ScrapingResult:
    """
    Scrape a single web page and return HTML content and metadata.
    
    This is the main entry point for the scraper. It's designed to be called
    multiple times and is optimized for scalability.
    
    Args:
        url: The URL to scrape
        method: Scraping method ("requests", "playwright", "selenium")
        timeout: Request timeout in seconds
        wait_for_selector: CSS selector to wait for (optional)
        wait_time: Additional wait time in seconds
        javascript_enabled: Whether to enable JavaScript execution
        user_agent: Custom user agent string (optional)
        headers: Additional HTTP headers (optional)
        cookies: Cookies to set (optional)
        viewport_width: Browser viewport width
        viewport_height: Browser viewport height
    
    Returns:
        ScrapingResult: Contains HTML content, metadata, and status information
    
    Example:
        >>> result = await scrape_url("https://example.com")
        >>> if result.success:
        >>>     print(f"Title: {result.metadata.title}")
        >>>     print(f"HTML length: {len(result.html_content)}")
        >>> else:
        >>>     print(f"Error: {result.error_message}")
    """
    
    # Create scraping request
    options = ScrapingOptions(
        timeout=timeout,
        wait_for_selector=wait_for_selector,
        wait_time=wait_time,
        javascript_enabled=javascript_enabled,
        method=ScrapingMethod(method.lower()),
        user_agent=user_agent,
        headers=headers or {},
        cookies=cookies or {},
        viewport_width=viewport_width,
        viewport_height=viewport_height
    )
    
    request = ScrapingRequest(url=url, options=options)
    
    # Get scraper engine and execute
    engine = get_scraper_engine()
    result = await engine.scrape(request)
    
    return result


async def scrape_multiple_urls(
    urls: list[str],
    concurrent_limit: int = 5,
    **kwargs
) -> list[ScrapingResult]:
    """
    Scrape multiple URLs concurrently with a limit on concurrent requests.
    
    Args:
        urls: List of URLs to scrape
        concurrent_limit: Maximum number of concurrent requests
        **kwargs: Additional arguments passed to scrape_url()
    
    Returns:
        List of ScrapingResult objects in the same order as input URLs
    """
    semaphore = asyncio.Semaphore(concurrent_limit)
    
    async def scrape_with_semaphore(url: str) -> ScrapingResult:
        async with semaphore:
            return await scrape_url(url, **kwargs)
    
    tasks = [scrape_with_semaphore(url) for url in urls]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Convert exceptions to failed results
    processed_results = []
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            processed_results.append(
                ScrapingResult(
                    success=False,
                    url=urls[i],
                    error_message=f"Exception: {str(result)}",
                    scraping_time=0.0,
                    method_used=ScrapingMethod(kwargs.get('method', 'playwright'))
                )
            )
        else:
            processed_results.append(result)
    
    return processed_results


def scrape_url_sync(url: str, **kwargs) -> ScrapingResult:
    """
    Synchronous wrapper for scrape_url().
    
    This function can be used when you need to call the scraper from
    synchronous code.
    
    Args:
        url: The URL to scrape
        **kwargs: Additional arguments passed to scrape_url()
    
    Returns:
        ScrapingResult: Contains HTML content, metadata, and status information
    """
    return asyncio.run(scrape_url(url, **kwargs))


async def cleanup_scraper():
    """
    Cleanup the global scraper engine resources.
    
    Call this function when you're done with scraping to free up resources.
    """
    global _scraper_engine
    if _scraper_engine:
        await _scraper_engine.cleanup()
        _scraper_engine = None


# Convenience functions for different scraping methods

async def scrape_with_requests(url: str, **kwargs) -> ScrapingResult:
    """Scrape using requests library (fastest, no JS support)"""
    return await scrape_url(url, method="requests", **kwargs)


async def scrape_with_playwright(url: str, **kwargs) -> ScrapingResult:
    """Scrape using Playwright (recommended, good balance of speed and features)"""
    return await scrape_url(url, method="playwright", **kwargs)


async def scrape_with_selenium(url: str, **kwargs) -> ScrapingResult:
    """Scrape using Selenium (most compatible but slower)"""
    return await scrape_url(url, method="selenium", **kwargs)
