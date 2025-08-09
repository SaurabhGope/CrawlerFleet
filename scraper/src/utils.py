import re
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from typing import Optional, Dict, Any
from .models import PageMetadata


def get_random_user_agent() -> str:
    """Get a random user agent string"""
    try:
        ua = UserAgent()
        return ua.random
    except Exception:
        # Fallback user agent if fake_useragent fails
        return "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"


def extract_metadata(html_content: str, base_url: str) -> PageMetadata:
    """Extract metadata from HTML content"""
    soup = BeautifulSoup(html_content, 'lxml')
    metadata = PageMetadata()
    
    # Basic metadata
    title_tag = soup.find('title')
    metadata.title = title_tag.get_text().strip() if title_tag else None
    
    # Meta tags
    meta_tags = soup.find_all('meta')
    for meta in meta_tags:
        name = meta.get('name', '').lower()
        property_attr = meta.get('property', '').lower()
        content = meta.get('content', '')
        
        if not content:
            continue
            
        # Standard meta tags
        if name == 'description':
            metadata.description = content
        elif name == 'keywords':
            metadata.keywords = content
        elif name == 'author':
            metadata.author = content
        elif name == 'robots':
            metadata.robots = content
        elif meta.get('charset'):
            metadata.charset = meta.get('charset')
        elif meta.get('http-equiv', '').lower() == 'content-language':
            metadata.language = content
            
        # Open Graph tags
        elif property_attr == 'og:title':
            metadata.og_title = content
        elif property_attr == 'og:description':
            metadata.og_description = content
        elif property_attr == 'og:image':
            metadata.og_image = urljoin(base_url, content)
        elif property_attr == 'og:url':
            metadata.og_url = content
            
        # Twitter Card tags
        elif name == 'twitter:title':
            metadata.twitter_title = content
        elif name == 'twitter:description':
            metadata.twitter_description = content
        elif name == 'twitter:image':
            metadata.twitter_image = urljoin(base_url, content)
    
    # Language from html tag
    if not metadata.language:
        html_tag = soup.find('html')
        if html_tag and html_tag.get('lang'):
            metadata.language = html_tag.get('lang')
    
    # Canonical URL
    canonical = soup.find('link', {'rel': 'canonical'})
    if canonical and canonical.get('href'):
        metadata.canonical_url = urljoin(base_url, canonical.get('href'))
    
    # Favicon
    favicon = soup.find('link', {'rel': 'icon'}) or soup.find('link', {'rel': 'shortcut icon'})
    if favicon and favicon.get('href'):
        metadata.favicon = urljoin(base_url, favicon.get('href'))
    
    return metadata


def extract_text_content(html_content: str) -> str:
    """Extract clean text content from HTML"""
    soup = BeautifulSoup(html_content, 'lxml')
    
    # Remove script and style elements
    for script in soup(["script", "style", "meta", "link"]):
        script.decompose()
    
    # Get text and clean it up
    text = soup.get_text()
    
    # Clean up whitespace
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = ' '.join(chunk for chunk in chunks if chunk)
    
    return text


def is_valid_url(url: str) -> bool:
    """Check if URL is valid"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def sanitize_headers(headers: Dict[str, Any]) -> Dict[str, str]:
    """Sanitize headers to ensure they are all strings"""
    sanitized = {}
    for key, value in headers.items():
        if isinstance(value, (list, tuple)):
            # Take first value if it's a list
            sanitized[str(key)] = str(value[0]) if value else ""
        else:
            sanitized[str(key)] = str(value)
    return sanitized


def get_domain_from_url(url: str) -> Optional[str]:
    """Extract domain from URL"""
    try:
        parsed = urlparse(url)
        return parsed.netloc
    except Exception:
        return None
