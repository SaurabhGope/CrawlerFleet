import asyncio
import time
from typing import Optional, Dict, Any
import requests
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

from .models import ScrapingRequest, ScrapingResult, ScrapingMethod, PageMetadata
from .utils import extract_metadata, extract_text_content, get_random_user_agent, sanitize_headers, is_valid_url


class ScraperEngine:
    """Core scraping engine with multiple methods"""
    
    def __init__(self):
        self._playwright_browser = None
        self._selenium_driver = None
    
    async def scrape(self, request: ScrapingRequest) -> ScrapingResult:
        """Main scraping function - single entry point"""
        start_time = time.time()
        
        # Validate URL
        if not is_valid_url(str(request.url)):
            return ScrapingResult(
                success=False,
                url=str(request.url),
                error_message="Invalid URL format",
                scraping_time=time.time() - start_time,
                method_used=request.options.method
            )
        
        try:
            # Choose scraping method
            if request.options.method == ScrapingMethod.REQUESTS:
                result = await self._scrape_with_requests(request, start_time)
            elif request.options.method == ScrapingMethod.PLAYWRIGHT:
                result = await self._scrape_with_playwright(request, start_time)
            elif request.options.method == ScrapingMethod.SELENIUM:
                result = await self._scrape_with_selenium(request, start_time)
            else:
                # Fallback to playwright
                result = await self._scrape_with_playwright(request, start_time)
            
            return result
            
        except Exception as e:
            return ScrapingResult(
                success=False,
                url=str(request.url),
                error_message=f"Unexpected error: {str(e)}",
                scraping_time=time.time() - start_time,
                method_used=request.options.method
            )
    
    async def _scrape_with_requests(self, request: ScrapingRequest, start_time: float) -> ScrapingResult:
        """Scrape using requests library (fastest, no JS support)"""
        try:
            # Prepare headers
            headers = {
                'User-Agent': request.options.user_agent or get_random_user_agent(),
                **request.options.headers
            }
            
            # Make request
            response = requests.get(
                str(request.url),
                headers=headers,
                cookies=request.options.cookies,
                timeout=request.options.timeout,
                allow_redirects=True
            )
            
            response.raise_for_status()
            html_content = response.text
            
            # Extract metadata and text
            metadata = extract_metadata(html_content, str(request.url))
            text_content = extract_text_content(html_content)
            
            return ScrapingResult(
                success=True,
                url=str(request.url),
                status_code=response.status_code,
                html_content=html_content,
                text_content=text_content,
                metadata=metadata,
                scraping_time=time.time() - start_time,
                method_used=ScrapingMethod.REQUESTS,
                response_headers=sanitize_headers(dict(response.headers)),
                final_url=response.url
            )
            
        except requests.exceptions.Timeout:
            return ScrapingResult(
                success=False,
                url=str(request.url),
                error_message=f"Request timeout after {request.options.timeout} seconds",
                scraping_time=time.time() - start_time,
                method_used=ScrapingMethod.REQUESTS
            )
        except requests.exceptions.RequestException as e:
            return ScrapingResult(
                success=False,
                url=str(request.url),
                error_message=f"Request failed: {str(e)}",
                scraping_time=time.time() - start_time,
                method_used=ScrapingMethod.REQUESTS
            )
    
    async def _scrape_with_playwright(self, request: ScrapingRequest, start_time: float) -> ScrapingResult:
        """Scrape using Playwright (best balance of speed and JS support)"""
        try:
            async with async_playwright() as p:
                # Launch browser
                browser = await p.chromium.launch(
                    headless=True,
                    args=['--no-sandbox', '--disable-dev-shm-usage']
                )
                
                # Create context with options
                context = await browser.new_context(
                    user_agent=request.options.user_agent or get_random_user_agent(),
                    viewport={
                        'width': request.options.viewport_width,
                        'height': request.options.viewport_height
                    },
                    extra_http_headers=request.options.headers
                )
                
                # Add cookies if provided
                if request.options.cookies:
                    await context.add_cookies([
                        {
                            'name': name,
                            'value': value,
                            'domain': self._get_domain_from_url(str(request.url)),
                            'path': '/'
                        }
                        for name, value in request.options.cookies.items()
                    ])
                
                page = await context.new_page()
                
                # Navigate to URL
                response = await page.goto(
                    str(request.url),
                    timeout=request.options.timeout * 1000,  # Playwright uses milliseconds
                    wait_until='domcontentloaded'
                )
                
                # Wait for selector if specified
                if request.options.wait_for_selector:
                    try:
                        await page.wait_for_selector(
                            request.options.wait_for_selector,
                            timeout=request.options.timeout * 1000
                        )
                    except PlaywrightTimeoutError:
                        pass  # Continue even if selector not found
                
                # Additional wait time
                if request.options.wait_time > 0:
                    await asyncio.sleep(request.options.wait_time)
                
                # Get content
                html_content = await page.content()
                final_url = page.url
                
                # Extract metadata and text
                metadata = extract_metadata(html_content, str(request.url))
                text_content = extract_text_content(html_content)
                
                # Get response headers
                response_headers = {}
                if response:
                    response_headers = sanitize_headers(response.headers)
                
                await browser.close()
                
                return ScrapingResult(
                    success=True,
                    url=str(request.url),
                    status_code=response.status if response else None,
                    html_content=html_content,
                    text_content=text_content,
                    metadata=metadata,
                    scraping_time=time.time() - start_time,
                    method_used=ScrapingMethod.PLAYWRIGHT,
                    response_headers=response_headers,
                    final_url=final_url
                )
                
        except PlaywrightTimeoutError:
            return ScrapingResult(
                success=False,
                url=str(request.url),
                error_message=f"Playwright timeout after {request.options.timeout} seconds",
                scraping_time=time.time() - start_time,
                method_used=ScrapingMethod.PLAYWRIGHT
            )
        except Exception as e:
            return ScrapingResult(
                success=False,
                url=str(request.url),
                error_message=f"Playwright error: {str(e)}",
                scraping_time=time.time() - start_time,
                method_used=ScrapingMethod.PLAYWRIGHT
            )
    
    async def _scrape_with_selenium(self, request: ScrapingRequest, start_time: float) -> ScrapingResult:
        """Scrape using Selenium (most compatible but slower)"""
        driver = None
        try:
            # Setup Chrome options
            chrome_options = ChromeOptions()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument(f'--window-size={request.options.viewport_width},{request.options.viewport_height}')
            
            if request.options.user_agent:
                chrome_options.add_argument(f'--user-agent={request.options.user_agent}')
            else:
                chrome_options.add_argument(f'--user-agent={get_random_user_agent()}')
            
            # Create driver
            driver = webdriver.Chrome(options=chrome_options)
            driver.set_page_load_timeout(request.options.timeout)
            
            # Add cookies if provided
            if request.options.cookies:
                driver.get(str(request.url))  # Need to navigate first to set cookies
                for name, value in request.options.cookies.items():
                    driver.add_cookie({'name': name, 'value': value})
            
            # Navigate to URL
            driver.get(str(request.url))
            
            # Wait for selector if specified
            if request.options.wait_for_selector:
                try:
                    WebDriverWait(driver, request.options.timeout).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, request.options.wait_for_selector))
                    )
                except TimeoutException:
                    pass  # Continue even if selector not found
            
            # Additional wait time
            if request.options.wait_time > 0:
                time.sleep(request.options.wait_time)
            
            # Get content
            html_content = driver.page_source
            final_url = driver.current_url
            
            # Extract metadata and text
            metadata = extract_metadata(html_content, str(request.url))
            text_content = extract_text_content(html_content)
            
            return ScrapingResult(
                success=True,
                url=str(request.url),
                html_content=html_content,
                text_content=text_content,
                metadata=metadata,
                scraping_time=time.time() - start_time,
                method_used=ScrapingMethod.SELENIUM,
                final_url=final_url
            )
            
        except TimeoutException:
            return ScrapingResult(
                success=False,
                url=str(request.url),
                error_message=f"Selenium timeout after {request.options.timeout} seconds",
                scraping_time=time.time() - start_time,
                method_used=ScrapingMethod.SELENIUM
            )
        except WebDriverException as e:
            return ScrapingResult(
                success=False,
                url=str(request.url),
                error_message=f"Selenium WebDriver error: {str(e)}",
                scraping_time=time.time() - start_time,
                method_used=ScrapingMethod.SELENIUM
            )
        finally:
            if driver:
                try:
                    driver.quit()
                except Exception:
                    pass  # Ignore cleanup errors
    
    def _get_domain_from_url(self, url: str) -> str:
        """Helper to extract domain from URL"""
        from urllib.parse import urlparse
        return urlparse(url).netloc
    
    async def cleanup(self):
        """Cleanup resources"""
        if self._playwright_browser:
            await self._playwright_browser.close()
            self._playwright_browser = None
        
        if self._selenium_driver:
            try:
                self._selenium_driver.quit()
            except Exception:
                pass
            self._selenium_driver = None
