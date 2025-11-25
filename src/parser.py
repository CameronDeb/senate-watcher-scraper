from bs4 import BeautifulSoup
from typing import Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class InsiderTrade:
    """Represents a single insider trade transaction."""
    issuer_name: str
    issuer_ticker: str
    issuer_cik: str
    owner_name: str
    owner_cik: str
    owner_title: str
    is_director: bool
    is_officer: bool
    is_ten_percent_owner: bool
    transaction_date: Optional[str]
    transaction_code: str
    shares: float
    price_per_share: Optional[float]
    total_value: Optional[float]
    shares_owned_after: float
    acquisition_or_disposal: str  # "A" or "D"
    filing_date: str


class Form4Parser:
    """Parses SEC Form 4 XML documents."""

    TRANSACTION_CODES = {
        "P": "Purchase",
        "S": "Sale",
        "A": "Grant/Award",
        "D": "Sale to Issuer",
        "F": "Tax Withholding",
        "M": "Option Exercise",
        "G": "Gift",
        "C": "Conversion",
        "J": "Other",
    }

    def parse(self, xml_content: str) -> list[InsiderTrade]:
        """Parse Form 4 XML and return list of transactions."""
        soup = BeautifulSoup(xml_content, "lxml-xml")
        trades = []

        # Get issuer info
        issuer = soup.find("issuer")
        issuer_name = self._get_text(issuer, "issuerName")
        issuer_ticker = self._get_text(issuer, "issuerTradingSymbol")
        issuer_cik = self._get_text(issuer, "issuerCik")

        # Get owner info
        owner = soup.find("reportingOwner")
        owner_id = owner.find("reportingOwnerId") if owner else None
        owner_name = self._get_text(owner_id, "rptOwnerName")
        owner_cik = self._get_text(owner_id, "rptOwnerCik")

        # Get relationship
        relationship = owner.find("reportingOwnerRelationship") if owner else None
        is_director = self._get_text(relationship, "isDirector") == "1"
        is_officer = self._get_text(relationship, "isOfficer") == "1"
        is_ten_percent = self._get_text(relationship, "isTenPercentOwner") == "1"
        owner_title = self._get_text(relationship, "officerTitle") or ""

        # Get filing date
        filing_date = self._get_text(soup, "periodOfReport")

        # Parse non-derivative transactions
        for txn in soup.find_all("nonDerivativeTransaction"):
            trade = self._parse_transaction(
                txn, issuer_name, issuer_ticker, issuer_cik,
                owner_name, owner_cik, owner_title,
                is_director, is_officer, is_ten_percent, filing_date
            )
            if trade:
                trades.append(trade)

        return trades

    def _parse_transaction(self, txn, issuer_name, issuer_ticker, issuer_cik,
                           owner_name, owner_cik, owner_title,
                           is_director, is_officer, is_ten_percent, filing_date) -> Optional[InsiderTrade]:
        """Parse a single transaction element."""
        try:
            # Transaction details
            txn_date = self._get_text(txn, "transactionDate value")
            txn_coding = txn.find("transactionCoding")
            txn_code = self._get_text(txn_coding, "transactionCode")

            # Amounts
            amounts = txn.find("transactionAmounts")
            shares = self._get_float(amounts, "transactionShares value")
            price = self._get_float(amounts, "transactionPricePerShare value")
            acq_disp = self._get_text(amounts, "transactionAcquiredDisposedCode value")

            # Post-transaction holdings
            post_txn = txn.find("postTransactionAmounts")
            shares_after = self._get_float(post_txn, "sharesOwnedFollowingTransaction value")

            total_value = (shares * price) if shares and price else None

            return InsiderTrade(
                issuer_name=issuer_name,
                issuer_ticker=issuer_ticker,
                issuer_cik=issuer_cik,
                owner_name=owner_name,
                owner_cik=owner_cik,
                owner_title=owner_title,
                is_director=is_director,
                is_officer=is_officer,
                is_ten_percent_owner=is_ten_percent,
                transaction_date=txn_date,
                transaction_code=txn_code,
                shares=shares or 0,
                price_per_share=price,
                total_value=total_value,
                shares_owned_after=shares_after or 0,
                acquisition_or_disposal=acq_disp or "",
                filing_date=filing_date or "",
            )
        except Exception as e:
            print(f"Error parsing transaction: {e}")
            return None

    def _get_text(self, element, tag: str) -> str:
        """Safely extract text from nested tags."""
        if element is None:
            return ""
        
        tags = tag.split()
        current = element
        for t in tags:
            current = current.find(t) if current else None
        
        return current.text.strip() if current and current.text else ""

    def _get_float(self, element, tag: str) -> Optional[float]:
        """Safely extract float from nested tags."""
        text = self._get_text(element, tag)
        try:
            return float(text) if text else None
        except ValueError:
            return None