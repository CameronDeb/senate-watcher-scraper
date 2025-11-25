import requests
from bs4 import BeautifulSoup
from ratelimit import limits, sleep_and_retry
from typing import Optional
import config


class InsiderTradesScraper:
    """Scrapes SEC EDGAR for Form 4 insider trading filings."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(config.HEADERS)

    @sleep_and_retry
    @limits(calls=config.RATE_LIMIT_CALLS, period=config.RATE_LIMIT_PERIOD)
    def _make_request(self, url: str) -> Optional[requests.Response]:
        """Rate-limited request to SEC servers."""
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            return response
        except requests.RequestException as e:
            print(f"Request failed: {e}")
            return None

    def get_latest_filings(self, count: int = 100) -> list[dict]:
        """Fetch latest Form 4 filings from SEC RSS feed."""
        url = f"{config.SEC_BASE_URL}/cgi-bin/browse-edgar?action=getcurrent&type=4&company=&dateb=&owner=only&count={count}&output=atom"
        
        response = self._make_request(url)
        if not response:
            return []

        soup = BeautifulSoup(response.content, "lxml-xml")
        entries = soup.find_all("entry")

        filings = []
        for entry in entries:
            filing = {
                "title": entry.find("title").text if entry.find("title") else None,
                "link": entry.find("link")["href"] if entry.find("link") else None,
                "updated": entry.find("updated").text if entry.find("updated") else None,
                "summary": entry.find("summary").text if entry.find("summary") else None,
            }
            filings.append(filing)

        return filings

    def get_form4_xml_url(self, filing_url: str) -> Optional[str]:
        """Extract the XML document URL from a filing page."""
        response = self._make_request(filing_url)
        if not response:
            return None

        soup = BeautifulSoup(response.content, "html.parser")
        
        # Find the XML file link in the filing table
        for link in soup.find_all("a"):
            href = link.get("href", "")
            if href.endswith(".xml") and "primary_doc" not in href:
                if not href.startswith("http"):
                    href = config.SEC_BASE_URL + href
                return href

        return None

    def get_form4_xml(self, xml_url: str) -> Optional[str]:
        """Fetch the raw XML content of a Form 4."""
        response = self._make_request(xml_url)
        return response.text if response else None

    def get_filings_by_ticker(self, ticker: str, count: int = 40) -> list[dict]:
        """Search for Form 4 filings by company ticker."""
        search_url = f"{config.SEC_BASE_URL}/cgi-bin/browse-edgar?action=getcompany&CIK={ticker}&type=4&dateb=&owner=only&count={count}&output=atom"
        
        response = self._make_request(search_url)
        if not response:
            return []

        soup = BeautifulSoup(response.content, "lxml-xml")
        entries = soup.find_all("entry")

        filings = []
        for entry in entries:
            filing = {
                "title": entry.find("title").text if entry.find("title") else None,
                "link": entry.find("link")["href"] if entry.find("link") else None,
                "updated": entry.find("updated").text if entry.find("updated") else None,
            }
            filings.append(filing)

        return filings