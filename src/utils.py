import csv
import json
import os
from datetime import datetime
from typing import Any
import config


def save_to_csv(data: list[Any], filename: str = None) -> str:
    """Save list of dataclass objects to CSV."""
    if not data:
        print("No data to save")
        return ""

    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"insider_trades_{timestamp}.csv"

    filepath = os.path.join(config.OUTPUT_DIR, filename)
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)

    # Convert dataclass to dict
    rows = [vars(item) for item in data]
    
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {len(rows)} records to {filepath}")
    return filepath


def save_to_json(data: list[Any], filename: str = None) -> str:
    """Save list of dataclass objects to JSON."""
    if not data:
        print("No data to save")
        return ""

    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"insider_trades_{timestamp}.json"

    filepath = os.path.join(config.OUTPUT_DIR, filename)
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)

    rows = [vars(item) for item in data]
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2, default=str)

    print(f"Saved {len(rows)} records to {filepath}")
    return filepath


def format_currency(value: float) -> str:
    """Format a number as USD currency."""
    if value is None:
        return "N/A"
    return f"${value:,.2f}"


def format_shares(value: float) -> str:
    """Format share count with commas."""
    if value is None:
        return "N/A"
    return f"{value:,.0f}"