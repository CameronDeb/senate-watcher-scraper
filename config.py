import os
from dotenv import load_dotenv

load_dotenv()

# SEC EDGAR API settings
SEC_BASE_URL = "https://www.sec.gov"
EDGAR_SEARCH_URL = "https://efts.sec.gov/LATEST/search-index"
FORM4_RSS_URL = "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=4&company=&dateb=&owner=only&count=100&output=atom"

# SEC requires identifying user agent
USER_AGENT = os.getenv("USER_AGENT", "InsiderTradesScraper contact@example.com")

HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept-Encoding": "gzip, deflate",
    "Host": "www.sec.gov"
}

# Rate limiting (SEC asks for max 10 requests/sec)
RATE_LIMIT_CALLS = 10
RATE_LIMIT_PERIOD = 1  # seconds

# Output settings
OUTPUT_DIR = "data"