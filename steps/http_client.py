"""
HTTP client wrapper with multiple fallback strategies.

Strategy:
1. Try curl_cffi first (fast, handles most sites)
2. Fall back to Playwright for JavaScript-heavy sites (Reddit, Cloudflare)
3. Fall back to SearXNG snippet (last resort)
"""

import signal
from typing import Optional
import trafilatura

try:
    from curl_cffi import requests as curl_requests
    CURL_CFFI_AVAILABLE = True
except ImportError:
    CURL_CFFI_AVAILABLE = False

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False


# Per-URL timeout
_FETCH_TIMEOUT = 15


class _TimeoutError(Exception):
    pass


def _timeout_handler(signum, frame):
    raise _TimeoutError()


def fetch_with_fallback(url: str, fallback_content: str = "") -> Optional[str]:
    """
    Fetch URL content using multiple strategies.
    
    Args:
        url: URL to fetch
        fallback_content: SearXNG snippet to use if all else fails
        
    Returns:
        Extracted text content, or None if all methods fail
    """
    # Strategy 1: curl_cffi (fast, handles most sites)
    if CURL_CFFI_AVAILABLE:
        content = _try_curl_cffi(url)
        if content:
            return content
    
    # Strategy 2: Playwright (JavaScript-heavy sites)
    if PLAYWRIGHT_AVAILABLE:
        content = _try_playwright(url)
        if content:
            return content
    
    # Strategy 3: Return fallback
    if fallback_content:
        return fallback_content
    
    return None


def _try_curl_cffi(url: str) -> Optional[str]:
    """Try fetching with curl_cffi."""
    try:
        resp = curl_requests.get(
            url, 
            impersonate="chrome110", 
            timeout=15,
            verify=False  # Some sites have SSL issues
        )
        
        if resp.status_code == 200:
            # Extract with trafilatura
            text = trafilatura.extract(
                resp.text, 
                include_comments=False, 
                include_tables=True
            )
            if text and len(text.strip()) > 100:
                return text.strip()
                
    except Exception as e:
        # Silently fail, will try next strategy
        pass
    
    return None


def _try_playwright(url: str) -> Optional[str]:
    """Try fetching with Playwright (real browser)."""
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=['--disable-blink-features=AutomationControlled']
            )
            
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": 1920, "height": 1080},
            )
            
            # Hide automation
            context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            """)
            
            page = context.new_page()
            
            # Navigate with shorter timeout for faster fallback
            page.goto(url, wait_until="domcontentloaded", timeout=20000)
            page.wait_for_timeout(2000)  # Let JS render
            
            html = page.content()
            browser.close()
            
            if html:
                # Extract with trafilatura
                text = trafilatura.extract(
                    html,
                    include_comments=False,
                    include_tables=True
                )
                if text and len(text.strip()) > 100:
                    return text.strip()
                    
    except Exception as e:
        # Silently fail
        pass
    
    return None
