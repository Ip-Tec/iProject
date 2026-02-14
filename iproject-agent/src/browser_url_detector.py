"""
Browser URL detector for iProject Agent
"""
import win32gui
import win32process
import psutil
import re
from urllib.parse import urlparse


class BrowserURLDetector:
    def __init__(self):
        self.supported_browsers = {
            'chrome.exe': self._get_chrome_url,
            'msedge.exe': self._get_edge_url,
            'firefox.exe': self._get_firefox_url
        }
        self.last_url = None
    
    def get_active_url(self, window_title, process_name):
        """
        Attempt to extract the current browser URL
        
        Args:
            window_title: Active window title
            process_name: Active process name
        
        Returns:
            str: URL or None if not a browser or URL not detectable
        """
        process_lower = process_name.lower()
        
        # Check if it's a supported browser
        if process_lower in self.supported_browsers:
            url = self.supported_browsers[process_lower](window_title)
            if url:
                self.last_url = url
                return url
        
        # Return last URL if current window is not a browser
        return self.last_url
    
    def _get_chrome_url(self, title):
        """Extract URL from Chrome window title"""
        return self._extract_url_from_title(title)
    
    def _get_edge_url(self, title):
        """Extract URL from Edge window title"""
        return self._extract_url_from_title(title)
    
    def _get_firefox_url(self, title):
        """Extract URL from Firefox window title"""
        return self._extract_url_from_title(title)
    
    def _extract_url_from_title(self, title):
        """
        Attempt to extract URL from window title
        
        Most browsers include the domain or URL in the title.
        This is a best-effort approach.
        """
        if not title:
            return None
        
        # Common patterns in browser titles
        # Example: "Google - Google Chrome" or "GitHub - Mozilla Firefox"
        
        # Check if title contains common URL patterns
        url_pattern = r'https?://[^\s]+'
        match = re.search(url_pattern, title)
        if match:
            return match.group(0)
        
        # If no direct URL, try to detect domain names
        # Look for patterns like "word.word" which might be domains
        domain_pattern = r'\b([a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}\b'
        match = re.search(domain_pattern, title)
        if match:
            domain = match.group(0)
            # Construct URL (assume https)
            return f"https://{domain}"
        
        return None


if __name__ == "__main__":
    # Test URL detection
    detector = BrowserURLDetector()
    
    test_titles = [
        ("Google - Google Chrome", "chrome.exe"),
        ("GitHub - Mozilla Firefox", "firefox.exe"),
        ("https://example.com - Microsoft Edge", "msedge.exe"),
        ("Calculator", "calc.exe")
    ]
    
    for title, process in test_titles:
        url = detector.get_active_url(title, process)
        print(f"Title: {title}")
        print(f"Process: {process}")
        print(f"URL: {url}")
        print()
