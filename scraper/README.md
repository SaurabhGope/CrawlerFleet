# Web Scraper Module

A scalable, production-ready web scraper built with Python that supports multiple scraping methods (Requests, Playwright, Selenium) and is designed for high-volume, concurrent operations.

## Features

- 🚀 **Single Function Interface**: Simple `scrape_url()` function for easy integration
- 🔄 **Multiple Scraping Methods**: 
  - **Requests**: Fastest, no JavaScript support
  - **Playwright**: Recommended, best balance of speed and features
  - **Selenium**: Most compatible, slower but works with complex sites
- ⚡ **Scalable Design**: Built for multiple concurrent requests
- 🎯 **Rich Metadata Extraction**: Automatically extracts titles, descriptions, Open Graph, Twitter Cards, etc.
- 🛡️ **Error Handling**: Comprehensive error handling and timeout management
- 🐳 **Containerized**: Ready for deployment with Docker

## Quick Start

### Basic Usage

```python
import asyncio
from scraper.src.scraper import scrape_url

# Simple scraping
async def main():
    result = await scrape_url("https://example.com")
    
    if result.success:
        print(f"Title: {result.metadata.title}")
        print(f"HTML length: {len(result.html_content)}")
        print(f"Scraped in: {result.scraping_time:.2f}s")
    else:
        print(f"Error: {result.error_message}")

asyncio.run(main())
```

### Advanced Usage

```python
# With custom options
result = await scrape_url(
    "https://example.com",
    method="playwright",  # or "requests", "selenium"
    timeout=30,
    wait_for_selector=".content",
    headers={"User-Agent": "Custom Bot"},
    cookies={"session": "abc123"}
)

# Multiple URLs concurrently
urls = ["https://site1.com", "https://site2.com", "https://site3.com"]
results = await scrape_multiple_urls(urls, concurrent_limit=5)
```

### Synchronous Usage

```python
from scraper.src.scraper import scrape_url_sync

# For use in non-async code
result = scrape_url_sync("https://example.com", method="requests")
```

## Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Install Browser for Playwright**:
   ```bash
   playwright install chromium
   ```

3. **For Selenium, install ChromeDriver**:
   - Download from [ChromeDriver](https://chromedriver.chromium.org/)
   - Add to PATH or use with `webdriver-manager`

## API Reference

### `scrape_url()`

Main scraping function with the following parameters:

- `url` (str): URL to scrape
- `method` (str): Scraping method ("requests", "playwright", "selenium")
- `timeout` (int): Request timeout in seconds (default: 30)
- `wait_for_selector` (str, optional): CSS selector to wait for
- `wait_time` (float): Additional wait time in seconds (default: 2.0)
- `user_agent` (str, optional): Custom user agent
- `headers` (dict, optional): Additional HTTP headers
- `cookies` (dict, optional): Cookies to set
- `viewport_width/height` (int): Browser viewport dimensions

### Return Value: `ScrapingResult`

```python
class ScrapingResult:
    success: bool                    # Whether scraping was successful
    url: str                        # Original URL
    status_code: int               # HTTP status code
    html_content: str              # Raw HTML content
    text_content: str              # Extracted text content
    metadata: PageMetadata         # Extracted metadata
    scraped_at: datetime           # Timestamp
    scraping_time: float           # Time taken in seconds
    method_used: str               # Method that was used
    error_message: str             # Error message if failed
    response_headers: dict         # HTTP response headers
    final_url: str                 # Final URL after redirects
```

### Metadata Extraction

The scraper automatically extracts:

- **Basic**: title, description, keywords, author, language
- **Open Graph**: og:title, og:description, og:image, og:url
- **Twitter Cards**: twitter:title, twitter:description, twitter:image  
- **Technical**: charset, canonical URL, favicon

## Scraping Methods Comparison

| Method | Speed | JavaScript | Memory Usage | Best For |
|--------|-------|------------|--------------|----------|
| Requests | ⚡⚡⚡ | ❌ | Low | Static HTML sites, APIs |
| Playwright | ⚡⚡ | ✅ | Medium | Modern web apps (Recommended) |
| Selenium | ⚡ | ✅ | High | Complex sites, maximum compatibility |

## Docker Usage

```bash
# Build the container
docker build -t web-scraper .

# Run the container
docker run -it web-scraper

# Run with volume for custom scripts
docker run -v $(pwd):/app/scripts web-scraper python scripts/my_scraper.py
```

## Examples

See `example_usage.py` for comprehensive examples including:

- Basic scraping with different methods
- Error handling
- Custom headers and options
- Concurrent scraping of multiple URLs
- Synchronous wrapper usage

## Performance Tips

1. **Choose the right method**:
   - Use `requests` for simple HTML pages
   - Use `playwright` for most modern websites
   - Use `selenium` only for complex sites that don't work with Playwright

2. **Concurrent scraping**:
   - Use `scrape_multiple_urls()` for multiple URLs
   - Limit concurrent requests to avoid overwhelming servers
   - Consider rate limiting for respectful scraping

3. **Resource management**:
   - Call `cleanup_scraper()` when done to free resources
   - Use the global scraper instance for efficiency
   - Monitor memory usage with Playwright/Selenium

## Error Handling

The scraper includes comprehensive error handling for:

- Invalid URLs
- Network timeouts
- HTTP errors (4xx, 5xx)
- JavaScript errors
- Browser crashes
- Resource exhaustion

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details.
