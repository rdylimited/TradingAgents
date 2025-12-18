"""
Complete Integration Example: TradingAgents with vLLM, Unusual Whales, and TradingView

This example demonstrates how to:
1. Use a local vLLM server for LLM inference (on your rdy-vllm server)
2. Integrate Unusual Whales API for options flow and dark pool data
3. Receive and use TradingView chart signals
4. Include the new Options Flow Analyst in your trading workflow

Prerequisites:
1. vLLM server running (on your rdy-vllm at http://10.10.10.20:8000)
2. Unusual Whales API key
3. TradingView webhook server running (optional)
4. Alpha Vantage API key (for fundamentals)
"""

import os
from dotenv import load_dotenv
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

# Load environment variables
load_dotenv()

# ============================================================================
# CONFIGURATION FOR VLLM + UNUSUAL WHALES + TRADINGVIEW
# ============================================================================

config = DEFAULT_CONFIG.copy()

# -----------------------------------------------------------------------------
# 1. Configure vLLM Server (your local rdy-vllm server)
# -----------------------------------------------------------------------------
# The vLLM server provides an OpenAI-compatible API endpoint
# Make sure your vLLM server is running on rdy-vllm (10.10.10.20:8000)

config["llm_provider"] = "openai"  # vLLM uses OpenAI-compatible API
config["backend_url"] = "http://10.10.10.20:8000/v1"  # Your vLLM server URL (Internal IP)
# Or use Tailscale IP: "http://100.115.36.67:8000/v1"

# Specify the model name that your vLLM server is serving
# Common options: meta-llama/Llama-3.1-70B-Instruct, mistralai/Mixtral-8x7B-Instruct-v0.1, etc.
config["deep_think_llm"] = "meta-llama/Llama-3.1-70B-Instruct"  # For complex reasoning
config["quick_think_llm"] = "meta-llama/Llama-3.1-70B-Instruct"  # For fast responses

# Note: If you want to use different models for deep/quick thinking,
# you'll need to run multiple vLLM instances or use model switching

# -----------------------------------------------------------------------------
# 2. Configure Data Vendors (Unusual Whales + TradingView + existing sources)
# -----------------------------------------------------------------------------
config["data_vendors"] = {
    # Keep existing data sources
    "core_stock_apis": "yfinance",           # Stock price data
    "technical_indicators": "yfinance",      # Technical indicators
    "fundamental_data": "alpha_vantage",     # Company fundamentals
    "news_data": "alpha_vantage",            # News data
    
    # Add new data sources
    "options_flow_data": "unusual_whales",   # Unusual Whales options flow & dark pool
    "trading_signals": "tradingview",        # TradingView chart alerts
}

# Optional: Override specific tools with different vendors
config["tool_vendors"] = {
    # Use Unusual Whales for insider transactions (better data than other sources)
    "get_insider_transactions": "unusual_whales",
}

# -----------------------------------------------------------------------------
# 3. Adjust Debate Rounds (optional - reduce for faster execution)
# -----------------------------------------------------------------------------
config["max_debate_rounds"] = 2  # Increase for more thorough analysis
config["max_risk_discuss_rounds"] = 2

# ============================================================================
# INITIALIZE TRADING AGENTS WITH OPTIONS FLOW ANALYST
# ============================================================================

# Include all analysts including the new options_flow analyst
selected_analysts = [
    "market",          # Technical analysis
    "social",          # Social media sentiment
    "news",            # News and macro analysis
    "fundamentals",    # Fundamental analysis
    "options_flow",    # NEW: Options flow, dark pool, TradingView signals
]

# Initialize the trading agents graph
print("=" * 80)
print("Initializing TradingAgents with vLLM + Unusual Whales + TradingView")
print("=" * 80)
print(f"\nConfiguration:")
print(f"  LLM Provider: {config['llm_provider']}")
print(f"  vLLM Server: {config['backend_url']}")
print(f"  Model: {config['deep_think_llm']}")
print(f"  Analysts: {', '.join(selected_analysts)}")
print(f"  Data Sources:")
for category, vendor in config['data_vendors'].items():
    print(f"    {category}: {vendor}")
print()

ta = TradingAgentsGraph(
    selected_analysts=selected_analysts,
    debug=True,
    config=config
)

# ============================================================================
# RUN ANALYSIS
# ============================================================================

# Example: Analyze NVDA on a specific date
ticker = "NVDA"
trade_date = "2024-05-10"

print(f"\n{'=' * 80}")
print(f"Running Analysis: {ticker} on {trade_date}")
print(f"{'=' * 80}\n")

try:
    # Run the analysis
    final_state, decision = ta.propagate(ticker, trade_date)
    
    print(f"\n{'=' * 80}")
    print(f"ANALYSIS COMPLETE")
    print(f"{'=' * 80}\n")
    
    # Display results from each analyst
    print("\n📊 MARKET ANALYSIS")
    print("-" * 80)
    print(final_state.get("market_report", "N/A"))
    
    print("\n💬 SOCIAL MEDIA SENTIMENT")
    print("-" * 80)
    print(final_state.get("sentiment_report", "N/A"))
    
    print("\n📰 NEWS ANALYSIS")
    print("-" * 80)
    print(final_state.get("news_report", "N/A"))
    
    print("\n📈 FUNDAMENTAL ANALYSIS")
    print("-" * 80)
    print(final_state.get("fundamentals_report", "N/A"))
    
    print("\n🐋 OPTIONS FLOW ANALYSIS (NEW)")
    print("-" * 80)
    print(final_state.get("options_flow_report", "N/A"))
    
    print("\n💼 TRADER DECISION")
    print("-" * 80)
    print(final_state.get("trader_investment_plan", "N/A"))
    
    print("\n⚠️ RISK ASSESSMENT")
    print("-" * 80)
    risk_state = final_state.get("risk_debate_state", {})
    print(risk_state.get("judge_decision", "N/A"))
    
    print("\n🎯 FINAL DECISION")
    print("=" * 80)
    print(final_state.get("final_trade_decision", "N/A"))
    print("=" * 80)
    
    # Simplified decision
    print(f"\n✅ Signal: {decision}")
    
except Exception as e:
    print(f"\n❌ Error during analysis: {e}")
    import traceback
    traceback.print_exc()

# ============================================================================
# OPTIONAL: REFLECTION AND MEMORY
# ============================================================================
# After executing the trade, you can reflect and update memory
# based on the actual returns/losses

# Example: After 1 week, the position returned +$1000
# ta.reflect_and_remember(returns_losses=1000)

print("\n" + "=" * 80)
print("Analysis complete!")
print("=" * 80)
