# Insider Trades Scraper

Scrapes SEC EDGAR Form 4 filings to track insider trading activity.

## Setup
```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Configure
copy .env.example .env
# Edit .env with your info
```

## Usage
```bash
# Get latest filings across all companies
python main.py --latest --count 50

# Get filings for a specific ticker
python main.py --ticker AAPL --count 20

# Output as JSON
python main.py --ticker TSLA --output json

# Output both CSV and JSON
python main.py --latest --output both
```

## Output

Data is saved to the `data/` folder with columns:
- `issuer_name`, `issuer_ticker`
- `owner_name`, `owner_title`
- `transaction_date`, `transaction_code`
- `shares`, `price_per_share`, `total_value`
- `acquisition_or_disposal` (A=Buy, D=Sell)

## Notes

- Respects SEC rate limits (10 req/sec)
- Requires valid User-Agent per SEC guidelines