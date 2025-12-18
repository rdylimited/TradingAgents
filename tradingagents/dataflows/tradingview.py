"""
TradingView Integration Module
Handles TradingView webhook signals and chart data retrieval
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import requests


class TradingViewSignalStore:
    """Store and retrieve TradingView webhook signals"""
    
    def __init__(self, cache_dir: str = None):
        self.cache_dir = cache_dir or os.path.join(
            os.path.dirname(__file__), "data_cache", "tradingview"
        )
        os.makedirs(self.cache_dir, exist_ok=True)
    
    def save_signal(self, signal: Dict[str, Any]) -> str:
        """Save a TradingView signal"""
        timestamp = datetime.now().isoformat()
        signal['received_at'] = timestamp
        
        ticker = signal.get('ticker', 'UNKNOWN')
        filename = f"{ticker}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(self.cache_dir, filename)
        
        with open(filepath, 'w') as f:
            json.dump(signal, f, indent=2)
        
        return filepath
    
    def get_recent_signals(
        self, 
        ticker: Optional[str] = None, 
        hours: int = 24
    ) -> List[Dict[str, Any]]:
        """Get recent TradingView signals"""
        signals = []
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        for filename in os.listdir(self.cache_dir):
            if not filename.endswith('.json'):
                continue
            
            if ticker and not filename.startswith(ticker):
                continue
            
            filepath = os.path.join(self.cache_dir, filename)
            try:
                with open(filepath, 'r') as f:
                    signal = json.load(f)
                    signal_time = datetime.fromisoformat(signal['received_at'])
                    
                    if signal_time >= cutoff_time:
                        signals.append(signal)
            except Exception as e:
                print(f"Error reading signal file {filename}: {e}")
        
        # Sort by timestamp, most recent first
        signals.sort(key=lambda x: x['received_at'], reverse=True)
        return signals


# Global signal store instance
_signal_store = None

def get_signal_store() -> TradingViewSignalStore:
    """Get or create the global signal store"""
    global _signal_store
    if _signal_store is None:
        _signal_store = TradingViewSignalStore()
    return _signal_store


def get_tradingview_signals(
    ticker: str,
    hours: int = 24,
    **kwargs
) -> str:
    """
    Retrieve TradingView signals for a ticker.
    
    Args:
        ticker: Stock ticker symbol
        hours: Look back period in hours (default: 24)
        
    Returns:
        Formatted string with TradingView signals
    """
    store = get_signal_store()
    signals = store.get_recent_signals(ticker=ticker, hours=hours)
    
    if not signals:
        return f"No TradingView signals found for {ticker} in the last {hours} hours."
    
    # Format the signals for the LLM
    result = f"TradingView Signals for {ticker} (Last {hours} hours):\n\n"
    
    for i, signal in enumerate(signals, 1):
        result += f"Signal #{i}:\n"
        result += f"  Time: {signal.get('received_at', 'Unknown')}\n"
        result += f"  Ticker: {signal.get('ticker', 'Unknown')}\n"
        result += f"  Action: {signal.get('action', 'Unknown')}\n"
        result += f"  Price: {signal.get('price', 'Unknown')}\n"
        result += f"  Timeframe: {signal.get('timeframe', 'Unknown')}\n"
        result += f"  Strategy: {signal.get('strategy', 'Unknown')}\n"
        
        # Add indicator values if present
        if 'indicators' in signal:
            result += f"  Indicators:\n"
            for key, value in signal['indicators'].items():
                result += f"    {key}: {value}\n"
        
        # Add custom message if present
        if 'message' in signal:
            result += f"  Message: {signal['message']}\n"
        
        result += "\n"
    
    return result


def parse_tradingview_webhook(webhook_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Parse and standardize TradingView webhook data.
    
    Example TradingView alert message format:
    {
        "ticker": "{{ticker}}",
        "action": "{{strategy.order.action}}",
        "price": {{close}},
        "time": "{{time}}",
        "timeframe": "{{interval}}",
        "strategy": "Your Strategy Name",
        "indicators": {
            "rsi": {{rsi}},
            "macd": {{macd}},
            "signal": {{macd_signal}}
        }
    }
    """
    # Handle different webhook formats
    if isinstance(webhook_data, str):
        try:
            webhook_data = json.loads(webhook_data)
        except json.JSONDecodeError:
            # If it's a simple text message, try to extract ticker
            return {
                'ticker': 'UNKNOWN',
                'action': 'alert',
                'message': webhook_data,
                'raw_data': webhook_data
            }
    
    # Standardize the data structure
    standardized = {
        'ticker': webhook_data.get('ticker', webhook_data.get('symbol', 'UNKNOWN')),
        'action': webhook_data.get('action', webhook_data.get('order.action', 'alert')),
        'price': webhook_data.get('price', webhook_data.get('close')),
        'timeframe': webhook_data.get('timeframe', webhook_data.get('interval')),
        'strategy': webhook_data.get('strategy', 'Unknown Strategy'),
        'time': webhook_data.get('time', datetime.now().isoformat()),
    }
    
    # Include indicators if present
    if 'indicators' in webhook_data:
        standardized['indicators'] = webhook_data['indicators']
    
    # Include any custom message
    if 'message' in webhook_data:
        standardized['message'] = webhook_data['message']
    
    # Keep raw data for reference
    standardized['raw_data'] = webhook_data
    
    return standardized


def save_tradingview_webhook(webhook_data: Dict[str, Any]) -> str:
    """
    Save incoming TradingView webhook data.
    
    Args:
        webhook_data: Raw webhook data from TradingView
        
    Returns:
        Path to saved signal file
    """
    # Parse and standardize the webhook data
    signal = parse_tradingview_webhook(webhook_data)
    
    # Save to signal store
    store = get_signal_store()
    filepath = store.save_signal(signal)
    
    return filepath


# Example usage and testing
if __name__ == "__main__":
    # Example: Simulate receiving a TradingView webhook
    example_webhook = {
        "ticker": "AAPL",
        "action": "buy",
        "price": 178.50,
        "time": "2024-05-10 10:30:00",
        "timeframe": "1h",
        "strategy": "RSI Oversold Reversal",
        "indicators": {
            "rsi": 28.5,
            "macd": -1.2,
            "macd_signal": -0.8
        },
        "message": "RSI crossed below 30, potential reversal signal"
    }
    
    # Save the webhook
    filepath = save_tradingview_webhook(example_webhook)
    print(f"Saved signal to: {filepath}")
    
    # Retrieve signals
    signals = get_tradingview_signals("AAPL", hours=24)
    print(signals)
