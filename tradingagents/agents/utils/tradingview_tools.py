"""
TradingView Integration Tools
Provides access to TradingView chart alerts and signals
"""

from langchain_core.tools import tool
from typing import Annotated
from tradingagents.dataflows.interface import route_to_vendor


@tool
def get_tradingview_signals(
    ticker: Annotated[str, "Ticker symbol"],
    hours: Annotated[int, "Look back period in hours"] = 24,
) -> str:
    """
    Retrieve TradingView chart alerts and signals for a given ticker symbol.
    Returns signals that were triggered by TradingView chart alerts and sent via webhook.
    
    This tool retrieves signals from your TradingView alerts that include:
    - Price action signals
    - Technical indicator crossovers
    - Strategy signals
    - Custom alert conditions
    
    To use this tool, you need to:
    1. Set up TradingView alerts with webhook notifications
    2. Configure the webhook to send data to your TradingView webhook server
    3. The signals will be automatically stored and retrieved by this tool
    
    Uses the configured trading_signals vendor (TradingView).
    
    Args:
        ticker (str): Ticker symbol
        hours (int): Look back period in hours (default 24)
        
    Returns:
        str: A formatted string containing recent TradingView signals including:
             - Timestamp of each signal
             - Action (buy/sell/alert)
             - Price at signal time
             - Timeframe (1m, 5m, 1h, 1d, etc.)
             - Strategy name
             - Indicator values (RSI, MACD, etc.)
             - Custom messages
    
    Example TradingView alert message format:
        {
            "ticker": "{{ticker}}",
            "action": "{{strategy.order.action}}",
            "price": {{close}},
            "timeframe": "{{interval}}",
            "strategy": "My Strategy Name",
            "indicators": {
                "rsi": {{rsi}},
                "macd": {{macd}}
            }
        }
    """
    return route_to_vendor("get_tradingview_signals", ticker, hours)
