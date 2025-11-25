import unittest
from src.scraper import InsiderTradesScraper
from src.parser import Form4Parser


class TestInsiderTradesScraper(unittest.TestCase):
    
    def setUp(self):
        self.scraper = InsiderTradesScraper()
        self.parser = Form4Parser()

    def test_get_latest_filings(self):
        """Test fetching latest filings."""
        filings = self.scraper.get_latest_filings(count=5)
        self.assertIsInstance(filings, list)
        self.assertLessEqual(len(filings), 5)

    def test_parser_transaction_codes(self):
        """Test transaction code mapping."""
        self.assertEqual(self.parser.TRANSACTION_CODES["P"], "Purchase")
        self.assertEqual(self.parser.TRANSACTION_CODES["S"], "Sale")


if __name__ == "__main__":
    unittest.main()