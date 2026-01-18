#!/usr/bin/env python3
"""
Fetch real-time market data for DCF model inputs.

Usage:
    python3 fetch_market_data.py TICKER

Output:
    TICKER_market_data.json - Market data including price, beta, 52-week range, analyst targets

Dependencies:
    pip install yfinance
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

try:
    import yfinance as yf
except ImportError:
    print("Error: yfinance not installed. Run: pip install yfinance")
    sys.exit(1)


def fetch_market_data(ticker: str) -> dict:
    """
    Fetch market data for a given ticker symbol.

    Args:
        ticker: Stock ticker symbol (e.g., 'AAPL', 'MSFT')

    Returns:
        Dictionary containing market data
    """
    stock = yf.Ticker(ticker)
    info = stock.info

    # Handle case where ticker is invalid
    if not info or info.get('regularMarketPrice') is None:
        raise ValueError(f"Unable to fetch data for ticker: {ticker}")

    # Extract current price
    current_price = info.get('regularMarketPrice') or info.get('currentPrice')

    # Extract 52-week high/low
    fifty_two_week_high = info.get('fiftyTwoWeekHigh')
    fifty_two_week_low = info.get('fiftyTwoWeekLow')

    # Extract beta (5Y monthly vs S&P 500)
    beta = info.get('beta')

    # Extract market cap
    market_cap = info.get('marketCap')

    # Extract shares outstanding
    shares_outstanding = info.get('sharesOutstanding')

    # Extract analyst price targets
    target_high = info.get('targetHighPrice')
    target_low = info.get('targetLowPrice')
    target_mean = info.get('targetMeanPrice')
    target_median = info.get('targetMedianPrice')

    # Use median as consensus if available, otherwise mean
    target_consensus = target_median or target_mean

    # Build output structure
    market_data = {
        "ticker": ticker.upper(),
        "fetch_timestamp": datetime.now().isoformat(),
        "current_price": current_price,
        "beta": beta,
        "52_week_high": fifty_two_week_high,
        "52_week_low": fifty_two_week_low,
        "market_cap": market_cap,
        "shares_outstanding": shares_outstanding,
        "analyst_targets": {
            "low": target_low,
            "consensus": target_consensus,
            "high": target_high,
            "mean": target_mean,
            "median": target_median
        },
        "company_name": info.get('longName') or info.get('shortName'),
        "currency": info.get('currency', 'USD'),
        "exchange": info.get('exchange')
    }

    return market_data


def format_currency(value: float | None, currency: str = "USD") -> str:
    """Format a value as currency for display."""
    if value is None:
        return "N/A"
    if currency == "USD":
        return f"${value:,.2f}"
    return f"{value:,.2f} {currency}"


def format_number(value: float | None, decimals: int = 2) -> str:
    """Format a number for display."""
    if value is None:
        return "N/A"
    return f"{value:,.{decimals}f}"


def format_market_cap(value: float | None) -> str:
    """Format market cap in billions/millions."""
    if value is None:
        return "N/A"
    if value >= 1e12:
        return f"${value / 1e12:,.2f}T"
    if value >= 1e9:
        return f"${value / 1e9:,.2f}B"
    if value >= 1e6:
        return f"${value / 1e6:,.2f}M"
    return f"${value:,.0f}"


def main():
    parser = argparse.ArgumentParser(
        description="Fetch real-time market data for DCF model"
    )
    parser.add_argument(
        "ticker",
        type=str,
        help="Stock ticker symbol (e.g., AAPL, MSFT)"
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        help="Output file path (default: TICKER_market_data.json)"
    )
    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Suppress console output"
    )

    args = parser.parse_args()
    ticker = args.ticker.upper()

    try:
        data = fetch_market_data(ticker)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error fetching market data: {e}", file=sys.stderr)
        sys.exit(1)

    # Determine output path
    output_path = args.output or f"{ticker}_market_data.json"

    # Write JSON output
    with open(output_path, 'w') as f:
        json.dump(data, f, indent=2)

    if not args.quiet:
        currency = data.get('currency', 'USD')
        print(f"\nMarket Data for {data['company_name']} ({ticker})")
        print("=" * 50)
        print(f"Current Price:      {format_currency(data['current_price'], currency)}")
        print(f"52-Week High:       {format_currency(data['52_week_high'], currency)}")
        print(f"52-Week Low:        {format_currency(data['52_week_low'], currency)}")
        print(f"Beta (5Y Monthly):  {format_number(data['beta'])}")
        print(f"Market Cap:         {format_market_cap(data['market_cap'])}")
        print()
        print("Analyst Price Targets:")
        print(f"  Low:              {format_currency(data['analyst_targets']['low'], currency)}")
        print(f"  Consensus:        {format_currency(data['analyst_targets']['consensus'], currency)}")
        print(f"  High:             {format_currency(data['analyst_targets']['high'], currency)}")
        print()
        print(f"Output saved to: {output_path}")


if __name__ == "__main__":
    main()
