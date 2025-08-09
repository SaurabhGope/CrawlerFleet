from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum


class ScrapingMethod(str, Enum):
    REQUESTS = "requests"
    PLAYWRIGHT = "playwright"
    SELENIUM = "selenium"


class ScrapingOptions(BaseModel):
    """Configuration options for scraping"""
    timeout: int = Field(default=30, description="Request timeout in seconds")
    wait_for_selector: Optional[str] = Field(default=None, description="CSS selector to wait for")
    wait_time: float = Field(default=2.0, description="Additional wait time in seconds")
    javascript_enabled: bool = Field(default=True, description="Enable JavaScript execution")
    method: ScrapingMethod = Field(default=ScrapingMethod.PLAYWRIGHT, description="Scraping method to use")
    user_agent: Optional[str] = Field(default=None, description="Custom user agent")
    headers: Dict[str, str] = Field(default_factory=dict, description="Additional headers")
    cookies: Dict[str, str] = Field(default_factory=dict, description="Cookies to set")
    viewport_width: int = Field(default=1920, description="Browser viewport width")
    viewport_height: int = Field(default=1080, description="Browser viewport height")


class ScrapingRequest(BaseModel):
    """Input model for scraping requests"""
    url: HttpUrl = Field(description="URL to scrape")
    options: ScrapingOptions = Field(default_factory=ScrapingOptions, description="Scraping options")


class PageMetadata(BaseModel):
    """Metadata extracted from a web page"""
    title: Optional[str] = None
    description: Optional[str] = None
    keywords: Optional[str] = None
    author: Optional[str] = None
    robots: Optional[str] = None
    canonical_url: Optional[str] = None
    og_title: Optional[str] = None
    og_description: Optional[str] = None
    og_image: Optional[str] = None
    og_url: Optional[str] = None
    twitter_title: Optional[str] = None
    twitter_description: Optional[str] = None
    twitter_image: Optional[str] = None
    charset: Optional[str] = None
    language: Optional[str] = None
    favicon: Optional[str] = None


class ScrapingResult(BaseModel):
    """Output model for scraping results"""
    success: bool = Field(description="Whether scraping was successful")
    url: str = Field(description="Original URL that was scraped")
    status_code: Optional[int] = Field(default=None, description="HTTP status code")
    html_content: Optional[str] = Field(default=None, description="Raw HTML content")
    text_content: Optional[str] = Field(default=None, description="Extracted text content")
    metadata: Optional[PageMetadata] = Field(default=None, description="Extracted page metadata")
    scraped_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp of scraping")
    scraping_time: float = Field(description="Time taken to scrape in seconds")
    method_used: ScrapingMethod = Field(description="Scraping method that was used")
    error_message: Optional[str] = Field(default=None, description="Error message if scraping failed")
    response_headers: Dict[str, str] = Field(default_factory=dict, description="Response headers")
    final_url: Optional[str] = Field(default=None, description="Final URL after redirects")
