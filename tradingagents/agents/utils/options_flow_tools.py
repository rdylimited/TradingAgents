"""
Options Flow and Dark Pool Data Tools
Provides access to Unusual Whales options flow, dark pool, and sentiment data
"""

from langchain_core.tools import tool
from typing import Annotated
from tradingagents.dataflows.interface import route_to_vendor


@tool
def get_options_flow(
    ticker: Annotated[str, "Ticker symbol"],
    date: Annotated[str, "Date in yyyy-mm-dd format (optional, defaults to today)"] = None,
    limit: Annotated[int, "Maximum number of records to return"] = 50,
) -> str:
    """
    Retrieve unusual options flow data for a given ticker symbol.
    Shows large, unusual options activity that may indicate institutional positioning.
    
    Uses the configured options_flow_data vendor (typically Unusual Whales).
    
    Args:
        ticker (str): Ticker symbol
        date (str, optional): Date in yyyy-mm-dd format (defaults to today)
        limit (int): Maximum number of records to return (default 50)
        
    Returns:
        str: A formatted string containing options flow data including:
             - Total unusual contracts
             - Total premium
             - Bullish vs bearish sentiment
             - Top largest trades with strike, expiry, and premium
    """
    return route_to_vendor("get_options_flow", ticker, date, limit)


@tool
def get_darkpool_data(
    ticker: Annotated[str, "Ticker symbol"],
    date: Annotated[str, "Date in yyyy-mm-dd format (optional, defaults to today)"] = None,
    limit: Annotated[int, "Maximum number of records to return"] = 50,
) -> str:
    """
    Retrieve dark pool trading data for a given ticker symbol.
    Dark pool trades are large off-exchange transactions typically made by institutions.
    
    Uses the configured options_flow_data vendor (typically Unusual Whales).
    
    Args:
        ticker (str): Ticker symbol
        date (str, optional): Date in yyyy-mm-dd format (defaults to today)
        limit (int): Maximum number of records to return (default 50)
        
    Returns:
        str: A formatted string containing dark pool data including:
             - Total number of dark pool trades
             - Total volume and value
             - Top significant prints with price and volume
    """
    return route_to_vendor("get_darkpool_data", ticker, date, limit)


@tool
def get_options_sentiment(
    ticker: Annotated[str, "Ticker symbol"],
    date: Annotated[str, "Date in yyyy-mm-dd format (optional)"] = None,
) -> str:
    """
    Retrieve overall options sentiment and market flow analysis for a ticker.
    Provides comprehensive sentiment scores, put/call ratios, and market tide.
    
    Uses the configured options_flow_data vendor (typically Unusual Whales).
    
    Args:
        ticker (str): Ticker symbol
        date (str, optional): Date in yyyy-mm-dd format
        
    Returns:
        str: A formatted string containing sentiment analysis including:
             - Overall sentiment (bullish/bearish/neutral)
             - Options flow score
             - Put/call ratio
             - Implied volatility rank
             - Market-wide sentiment (market tide)
    """
    return route_to_vendor("get_options_sentiment", ticker, date)
