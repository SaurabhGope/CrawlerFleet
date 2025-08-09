"""
Example usage of the web scraper

This script demonstrates how to use the scraper with different methods
and configurations.
"""

import asyncio
import sys
import os

# Add the src directory to the path so we can import the scraper
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.scraper import scrape_url, scrape_url_sync, scrape_multiple_urls, cleanup_scraper


async def main():
    """Main example function"""
    
    print("=== Web Scraper Example ===\n")
    
    # Example 1: Simple scraping with Playwright (recommended)
    print("1. Simple scraping with Playwright:")
    result = await scrape_url("https://httpbin.org/html")
    
    if result.success:
        print(f"   ✓ Success! Status: {result.status_code}")
        print(f"   ✓ Title: {result.metadata.title}")
        print(f"   ✓ HTML length: {len(result.html_content)} characters")
        print(f"   ✓ Text content preview: {result.text_content[:100]}...")
        print(f"   ✓ Scraping time: {result.scraping_time:.2f}s")
    else:
        print(f"   ✗ Failed: {result.error_message}")
    
    print("\n" + "="*50 + "\n")
    
    # Example 2: Scraping with requests (faster, no JS)
    print("2. Scraping with requests (no JavaScript):")
    result = await scrape_url("https://httpbin.org/html", method="requests", timeout=10)
    
    if result.success:
        print(f"   ✓ Success! Status: {result.status_code}")
        print(f"   ✓ Method used: {result.method_used}")
        print(f"   ✓ Scraping time: {result.scraping_time:.2f}s")
    else:
        print(f"   ✗ Failed: {result.error_message}")
    
    print("\n" + "="*50 + "\n")
    
    # Example 3: Scraping with custom options
    print("3. Scraping with custom options:")
    result = await scrape_url(
        "https://example.com",
        method="playwright",
        timeout=15,
        wait_time=1.0,
        headers={"Accept-Language": "en-US,en;q=0.9"},
        viewport_width=1280,
        viewport_height=720
    )
    
    if result.success:
        print(f"   ✓ Success! Title: {result.metadata.title}")
        print(f"   ✓ Final URL: {result.final_url}")
        print(f"   ✓ Language: {result.metadata.language}")
    else:
        print(f"   ✗ Failed: {result.error_message}")
    
    print("\n" + "="*50 + "\n")
    
    # Example 4: Multiple URLs concurrently
    print("4. Scraping multiple URLs concurrently:")
    urls = [
        "https://httpbin.org/html",
        "https://example.com",
        "https://httpbin.org/json"
    ]
    
    results = await scrape_multiple_urls(urls, concurrent_limit=2, method="requests")
    
    for i, result in enumerate(results):
        if result.success:
            print(f"   ✓ URL {i+1}: {result.metadata.title or 'No title'} ({result.scraping_time:.2f}s)")
        else:
            print(f"   ✗ URL {i+1}: {result.error_message}")
    
    print("\n" + "="*50 + "\n")
    
    # Example 5: Error handling
    print("5. Error handling with invalid URL:")
    result = await scrape_url("not-a-valid-url")
    
    if not result.success:
        print(f"   ✓ Properly handled error: {result.error_message}")
    
    print("\n" + "="*50 + "\n")
    
    # Cleanup resources
    print("Cleaning up resources...")
    await cleanup_scraper()
    print("✓ Cleanup complete!")


def sync_example():
    """Example using synchronous wrapper"""
    print("\n=== Synchronous Example ===\n")
    
    # Using synchronous wrapper
    result = scrape_url_sync("https://httpbin.org/html", method="requests")
    
    if result.success:
        print(f"✓ Sync scraping successful!")
        print(f"✓ Title: {result.metadata.title}")
    else:
        print(f"✗ Sync scraping failed: {result.error_message}")


if __name__ == "__main__":
    # Run async examples
    asyncio.run(main())
    
    # Run sync example
    sync_example()
    
    print("\n🎉 All examples completed!")
