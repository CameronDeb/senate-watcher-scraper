from src.scraper import InsiderTradesScraper
from src.parser import Form4Parser
from src.utils import save_to_csv, save_to_json, format_currency
import argparse


def main():
    parser = argparse.ArgumentParser(description="Scrape SEC Form 4 insider trades")
    parser.add_argument("--ticker", "-t", help="Company ticker symbol (e.g., AAPL)")
    parser.add_argument("--count", "-c", type=int, default=20, help="Number of filings to fetch")
    parser.add_argument("--output", "-o", choices=["csv", "json", "both"], default="csv")
    parser.add_argument("--latest", "-l", action="store_true", help="Get latest filings across all companies")
    
    args = parser.parse_args()

    scraper = InsiderTradesScraper()
    form4_parser = Form4Parser()
    all_trades = []

    if args.latest:
        print(f"Fetching latest {args.count} Form 4 filings...")
        filings = scraper.get_latest_filings(count=args.count)
    elif args.ticker:
        print(f"Fetching Form 4 filings for {args.ticker.upper()}...")
        filings = scraper.get_filings_by_ticker(args.ticker, count=args.count)
    else:
        print("Please specify --ticker or --latest")
        return

    print(f"Found {len(filings)} filings. Parsing...")

    for i, filing in enumerate(filings):
        filing_url = filing.get("link")
        if not filing_url:
            continue

        xml_url = scraper.get_form4_xml_url(filing_url)
        if not xml_url:
            continue

        xml_content = scraper.get_form4_xml(xml_url)
        if not xml_content:
            continue

        trades = form4_parser.parse(xml_content)
        all_trades.extend(trades)
        
        print(f"  [{i+1}/{len(filings)}] Parsed {len(trades)} transactions")

    print(f"\nTotal transactions found: {len(all_trades)}")

    # Display sample
    for trade in all_trades[:5]:
        action = "Bought" if trade.acquisition_or_disposal == "A" else "Sold"
        print(f"  {trade.owner_name} ({trade.owner_title}) {action} {trade.shares:,.0f} shares of {trade.issuer_ticker} @ {format_currency(trade.price_per_share)}")

    # Save output
    if all_trades:
        if args.output in ["csv", "both"]:
            save_to_csv(all_trades)
        if args.output in ["json", "both"]:
            save_to_json(all_trades)


if __name__ == "__main__":
    main()