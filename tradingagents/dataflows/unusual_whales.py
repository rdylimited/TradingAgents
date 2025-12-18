"""
Unusual Whales API Integration Module
Provides options flow, dark pool data, insider trades, and market sentiment
API Documentation: https://docs.unusualwhales.com/
"""

import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import requests


class UnusualWhalesAPI:
    """Client for Unusual Whales API"""
    
    BASE_URL = "https://api.unusualwhales.com/api"
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("UNUSUAL_WHALES_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Unusual Whales API key required. Set UNUSUAL_WHALES_API_KEY environment variable "
                "or pass api_key parameter."
            )
        
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json"
        }
        
        # Cache directory
        self.cache_dir = os.path.join(
            os.path.dirname(__file__), "data_cache", "unusual_whales"
        )
        os.makedirs(self.cache_dir, exist_ok=True)
    
    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """Make an API request with error handling"""
        url = f"{self.BASE_URL}/{endpoint}"
        
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if response.status_code == 429:
                raise Exception("Unusual Whales API rate limit exceeded")
            elif response.status_code == 401:
                raise Exception("Unusual Whales API authentication failed. Check your API key.")
            else:
                raise Exception(f"Unusual Whales API error: {e}")
        except Exception as e:
            raise Exception(f"Error calling Unusual Whales API: {e}")
    
    def get_options_flow(
        self, 
        ticker: str, 
        date: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict]:
        """
        Get options flow data for a ticker.
        Shows large unusual options activity.
        
        Args:
            ticker: Stock ticker symbol
            date: Date in YYYY-MM-DD format (default: today)
            limit: Maximum number of records to return
        """
        params = {
            "ticker": ticker.upper(),
            "limit": limit
        }
        
        if date:
            params["date"] = date
        
        data = self._make_request("options/flow", params)
        return data.get("data", [])
    
    def get_darkpool_flow(
        self, 
        ticker: str, 
        date: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict]:
        """
        Get dark pool trading data for a ticker.
        Shows off-exchange institutional trading activity.
        
        Args:
            ticker: Stock ticker symbol
            date: Date in YYYY-MM-DD format (default: today)
            limit: Maximum number of records
        """
        params = {
            "ticker": ticker.upper(),
            "limit": limit
        }
        
        if date:
            params["date"] = date
        
        data = self._make_request("darkpool/flow", params)
        return data.get("data", [])
    
    def get_insider_trades(
        self, 
        ticker: str,
        limit: int = 20
    ) -> List[Dict]:
        """
        Get insider trading activity for a ticker.
        
        Args:
            ticker: Stock ticker symbol
            limit: Maximum number of records
        """
        params = {
            "ticker": ticker.upper(),
            "limit": limit
        }
        
        data = self._make_request("insider-trades", params)
        return data.get("data", [])
    
    def get_congress_trades(
        self, 
        ticker: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict]:
        """
        Get congressional trading activity.
        
        Args:
            ticker: Stock ticker symbol (optional, None for all)
            limit: Maximum number of records
        """
        params = {"limit": limit}
        
        if ticker:
            params["ticker"] = ticker.upper()
        
        data = self._make_request("congress-trades", params)
        return data.get("data", [])
    
    def get_market_tide(self, date: Optional[str] = None) -> Dict:
        """
        Get market-wide options flow sentiment (bullish vs bearish).
        
        Args:
            date: Date in YYYY-MM-DD format (default: today)
        """
        params = {}
        if date:
            params["date"] = date
        
        data = self._make_request("market/tide", params)
        return data.get("data", {})
    
    def get_stock_sentiment(self, ticker: str) -> Dict:
        """
        Get overall sentiment and flow metrics for a ticker.
        
        Args:
            ticker: Stock ticker symbol
        """
        params = {"ticker": ticker.upper()}
        data = self._make_request("stock/sentiment", params)
        return data.get("data", {})


# Global API client instance
_api_client = None

def get_api_client() -> UnusualWhalesAPI:
    """Get or create the global API client"""
    global _api_client
    if _api_client is None:
        _api_client = UnusualWhalesAPI()
    return _api_client


def get_unusual_whales_options_flow(
    ticker: str,
    date: Optional[str] = None,
    limit: int = 50,
    **kwargs
) -> str:
    """
    Get options flow data from Unusual Whales.
    
    Args:
        ticker: Stock ticker symbol
        date: Date in YYYY-MM-DD format (optional)
        limit: Maximum records to return
        
    Returns:
        Formatted string with options flow data
    """
    try:
        client = get_api_client()
        flow_data = client.get_options_flow(ticker, date, limit)
        
        if not flow_data:
            return f"No options flow data found for {ticker}."
        
        # Format the data for LLM analysis
        result = f"Unusual Whales Options Flow for {ticker}:\n\n"
        result += f"Total unusual options contracts: {len(flow_data)}\n\n"
        
        # Aggregate metrics
        total_premium = sum(float(item.get('premium', 0)) for item in flow_data)
        bullish_count = sum(1 for item in flow_data if item.get('sentiment') == 'bullish')
        bearish_count = sum(1 for item in flow_data if item.get('sentiment') == 'bearish')
        
        result += f"Total Premium: ${total_premium:,.0f}\n"
        result += f"Bullish Trades: {bullish_count}\n"
        result += f"Bearish Trades: {bearish_count}\n"
        result += f"Bull/Bear Ratio: {bullish_count/max(bearish_count, 1):.2f}\n\n"
        
        # Top 10 largest trades
        sorted_flow = sorted(flow_data, key=lambda x: float(x.get('premium', 0)), reverse=True)
        result += "Top 10 Largest Options Trades:\n"
        
        for i, trade in enumerate(sorted_flow[:10], 1):
            result += f"\n{i}. "
            result += f"Type: {trade.get('put_call', 'Unknown')} | "
            result += f"Strike: ${trade.get('strike', 'N/A')} | "
            result += f"Expiry: {trade.get('expiration_date', 'N/A')} | "
            result += f"Premium: ${float(trade.get('premium', 0)):,.0f} | "
            result += f"Sentiment: {trade.get('sentiment', 'neutral')} | "
            result += f"Size: {trade.get('size', 'N/A')} contracts"
        
        return result
        
    except Exception as e:
        return f"Error retrieving Unusual Whales options flow: {str(e)}"


def get_unusual_whales_darkpool(
    ticker: str,
    date: Optional[str] = None,
    limit: int = 50,
    **kwargs
) -> str:
    """
    Get dark pool trading data from Unusual Whales.
    
    Args:
        ticker: Stock ticker symbol
        date: Date in YYYY-MM-DD format (optional)
        limit: Maximum records to return
        
    Returns:
        Formatted string with dark pool data
    """
    try:
        client = get_api_client()
        darkpool_data = client.get_darkpool_flow(ticker, date, limit)
        
        if not darkpool_data:
            return f"No dark pool data found for {ticker}."
        
        result = f"Unusual Whales Dark Pool Activity for {ticker}:\n\n"
        
        # Aggregate metrics
        total_value = sum(float(item.get('value', 0)) for item in darkpool_data)
        total_volume = sum(int(item.get('volume', 0)) for item in darkpool_data)
        
        result += f"Total Dark Pool Trades: {len(darkpool_data)}\n"
        result += f"Total Volume: {total_volume:,} shares\n"
        result += f"Total Value: ${total_value:,.0f}\n\n"
        
        # Recent significant trades
        sorted_darkpool = sorted(darkpool_data, key=lambda x: float(x.get('value', 0)), reverse=True)
        result += "Top 10 Dark Pool Prints:\n"
        
        for i, trade in enumerate(sorted_darkpool[:10], 1):
            result += f"\n{i}. "
            result += f"Time: {trade.get('time', 'N/A')} | "
            result += f"Price: ${trade.get('price', 'N/A')} | "
            result += f"Volume: {int(trade.get('volume', 0)):,} | "
            result += f"Value: ${float(trade.get('value', 0)):,.0f}"
        
        return result
        
    except Exception as e:
        return f"Error retrieving Unusual Whales dark pool data: {str(e)}"


def get_unusual_whales_insider_trades(
    ticker: str,
    limit: int = 20,
    **kwargs
) -> str:
    """
    Get insider trading data from Unusual Whales.
    
    Args:
        ticker: Stock ticker symbol
        limit: Maximum records to return
        
    Returns:
        Formatted string with insider trading data
    """
    try:
        client = get_api_client()
        insider_data = client.get_insider_trades(ticker, limit)
        
        if not insider_data:
            return f"No insider trading data found for {ticker}."
        
        result = f"Unusual Whales Insider Trades for {ticker}:\n\n"
        
        # Aggregate metrics
        buy_trades = [t for t in insider_data if t.get('transaction_type', '').lower() == 'buy']
        sell_trades = [t for t in insider_data if t.get('transaction_type', '').lower() == 'sell']
        
        result += f"Total Insider Trades: {len(insider_data)}\n"
        result += f"Buys: {len(buy_trades)} | Sells: {len(sell_trades)}\n\n"
        
        result += "Recent Insider Transactions:\n"
        
        for i, trade in enumerate(insider_data[:15], 1):
            result += f"\n{i}. "
            result += f"Insider: {trade.get('insider_name', 'Unknown')} | "
            result += f"Type: {trade.get('transaction_type', 'N/A')} | "
            result += f"Shares: {trade.get('shares', 'N/A'):,} | "
            result += f"Price: ${trade.get('price', 'N/A')} | "
            result += f"Date: {trade.get('transaction_date', 'N/A')}"
        
        return result
        
    except Exception as e:
        return f"Error retrieving Unusual Whales insider trades: {str(e)}"


def get_unusual_whales_market_sentiment(
    ticker: str,
    date: Optional[str] = None,
    **kwargs
) -> str:
    """
    Get comprehensive sentiment and flow analysis from Unusual Whales.
    
    Args:
        ticker: Stock ticker symbol
        date: Date in YYYY-MM-DD format (optional)
        
    Returns:
        Formatted string with sentiment analysis
    """
    try:
        client = get_api_client()
        
        # Get multiple data points
        sentiment = client.get_stock_sentiment(ticker)
        market_tide = client.get_market_tide(date)
        
        result = f"Unusual Whales Market Analysis for {ticker}:\n\n"
        
        # Stock-specific sentiment
        result += "Stock Sentiment:\n"
        result += f"  Overall: {sentiment.get('overall_sentiment', 'neutral')}\n"
        result += f"  Options Flow Score: {sentiment.get('flow_score', 'N/A')}/100\n"
        result += f"  Put/Call Ratio: {sentiment.get('put_call_ratio', 'N/A')}\n"
        result += f"  Implied Volatility Rank: {sentiment.get('iv_rank', 'N/A')}%\n\n"
        
        # Market-wide tide
        result += "Market Tide (Overall Market Sentiment):\n"
        result += f"  Direction: {market_tide.get('direction', 'neutral')}\n"
        result += f"  Bullish Flow: {market_tide.get('bullish_premium', 0):,.0f}\n"
        result += f"  Bearish Flow: {market_tide.get('bearish_premium', 0):,.0f}\n"
        
        return result
        
    except Exception as e:
        return f"Error retrieving Unusual Whales sentiment: {str(e)}"


# Example usage
if __name__ == "__main__":
    # Test with environment variable
    print("Testing Unusual Whales API integration...")
    
    try:
        # Test options flow
        flow = get_unusual_whales_options_flow("AAPL", limit=10)
        print(flow)
        
        # Test dark pool
        darkpool = get_unusual_whales_darkpool("AAPL", limit=10)
        print(darkpool)
        
        # Test sentiment
        sentiment = get_unusual_whales_market_sentiment("AAPL")
        print(sentiment)
        
    except Exception as e:
        print(f"Test failed: {e}")
        print("Make sure to set UNUSUAL_WHALES_API_KEY environment variable")
