# Integration Summary: TradingView, Unusual Whales & vLLM

## 🎉 What Was Built

Your TradingAgents platform now includes three powerful new capabilities:

### 1. 🖥️ vLLM Local Server Support
- Run LLMs locally on your GPU server (rdy-vllm: 10.10.10.20)
- OpenAI-compatible API endpoint
- Supports any model compatible with vLLM
- No external API costs for inference
- Full privacy and control

### 2. 🐋 Unusual Whales Integration
- **Options Flow**: Track large institutional options bets
- **Dark Pool Data**: Monitor off-exchange block trades
- **Insider Trades**: SEC-reported insider transactions
- **Market Sentiment**: Put/call ratios, IV rank, flow scores
- **Congress Trades**: Congressional stock activity

### 3. 📊 TradingView Chart Signals
- Receive TradingView alerts via webhook
- Store and analyze chart signals
- Integrate technical alerts with fundamental analysis
- Support for custom indicators and strategies

## 📁 New Files Created

```
/workspace/
├── tradingagents/
│   ├── dataflows/
│   │   ├── tradingview.py                    # TradingView webhook handler
│   │   ├── unusual_whales.py                 # Unusual Whales API client
│   │   └── interface.py                      # Updated with new vendors
│   └── agents/
│       ├── analysts/
│       │   └── options_flow_analyst.py       # NEW analyst combining UW + TV
│       └── utils/
│           ├── options_flow_tools.py         # Options flow LangChain tools
│           ├── tradingview_tools.py          # TradingView signal tools
│           ├── agent_utils.py                # Updated with new imports
│           └── agent_states.py               # Added options_flow_report
│
├── tradingview_webhook_server.py            # Webhook receiver server
├── example_vllm_unusualwhales_tradingview.py  # Complete working example
├── INTEGRATION_GUIDE.md                      # Detailed setup guide
├── QUICKSTART.md                             # 10-minute setup guide
├── INTEGRATION_SUMMARY.md                    # This file
├── .env.example                              # Updated with new API keys
└── requirements.txt                          # Added Flask dependency
```

## 🔧 Modified Files

- `tradingagents/default_config.py` - Added vLLM support and new data vendors
- `tradingagents/agents/__init__.py` - Exported new analyst
- `tradingagents/dataflows/interface.py` - Registered new data sources
- `.env.example` - Added new environment variables
- `requirements.txt` - Added Flask for webhook server

## 🚀 How to Use

### Quick Start (10 minutes)
Follow [QUICKSTART.md](./QUICKSTART.md)

### Detailed Setup
See [INTEGRATION_GUIDE.md](./INTEGRATION_GUIDE.md)

### Example Code

```python
from dotenv import load_dotenv
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

load_dotenv()

config = DEFAULT_CONFIG.copy()

# Configure vLLM
config["llm_provider"] = "openai"
config["backend_url"] = "http://10.10.10.20:8000/v1"
config["deep_think_llm"] = "meta-llama/Llama-3.1-70B-Instruct"
config["quick_think_llm"] = "meta-llama/Llama-3.1-70B-Instruct"

# Configure data vendors
config["data_vendors"] = {
    "core_stock_apis": "yfinance",
    "technical_indicators": "yfinance",
    "fundamental_data": "alpha_vantage",
    "news_data": "alpha_vantage",
    "options_flow_data": "unusual_whales",  # NEW
    "trading_signals": "tradingview",        # NEW
}

# Include all analysts including the new options_flow analyst
selected_analysts = ["market", "social", "news", "fundamentals", "options_flow"]

ta = TradingAgentsGraph(selected_analysts=selected_analysts, debug=True, config=config)
final_state, decision = ta.propagate("NVDA", "2024-05-10")

print("Decision:", decision)
print("Options Flow Report:", final_state["options_flow_report"])
```

## 🏗️ Architecture

### Data Flow
```
TradingView Alerts → Webhook Server → Local Storage
                                          ↓
Unusual Whales API ←──────────────→ Options Flow Analyst
                                          ↓
vLLM Server (GPU) ←────────────────→ All Analysts → Decision
```

### Network Topology (Your Rdy Ecosystem)
```
┌─────────────────────────────────────────────────────────────┐
│  rdy-gateway (100) - 10.10.10.1                            │
│  ├─ Proxy for internet access                              │
│  └─ Can route external TradingView webhooks                │
└─────────────────────────────────────────────────────────────┘
                    │
    ┌───────────────┼───────────────┐
    │               │               │
┌───▼────────────┐ ┌▼──────────────┐ ┌────────────────┐
│ rdy-vllm (101) │ │rdyorchestrator│ │   rdy-db (102) │
│ 10.10.10.20    │ │(104)          │ │   10.10.10.50  │
│                │ │10.10.10.21    │ │                │
│ vLLM Server    │ │               │ │  PostgreSQL    │
│ 2x RTX 6000    │ │TradingAgents  │ │  (optional)    │
│ Port 8000      │ │+ Webhook Svr  │ │                │
└────────────────┘ └───────────────┘ └────────────────┘
                         │
                         ├─► Unusual Whales API (external)
                         ├─► Alpha Vantage API (external)
                         └─► Yahoo Finance (external)
```

## 📊 New Analyst: Options Flow

The Options Flow Analyst combines multiple data sources:

1. **Unusual Whales Options Flow**
   - Large institutional options bets
   - Strike prices and expirations
   - Bullish vs bearish sentiment
   - Premium amounts

2. **Dark Pool Activity**
   - Off-exchange institutional trades
   - Large block prints
   - Accumulation/distribution patterns

3. **TradingView Signals**
   - Chart pattern alerts
   - Technical indicator triggers
   - Strategy signals
   - Custom alerts

4. **Market Sentiment**
   - Put/call ratios
   - Implied volatility rank
   - Options flow scores
   - Market-wide tide

### Sample Output

```
🐋 OPTIONS FLOW ANALYSIS

Unusual Whales Options Flow for NVDA:
- Total Premium: $45,200,000
- Bullish Trades: 73
- Bearish Trades: 27
- Bull/Bear Ratio: 2.70

Top Unusual Trade:
- Type: CALL | Strike: $950 | Expiry: 2024-06-21
- Premium: $8,500,000 | Sentiment: bullish

Dark Pool Activity:
- Total Volume: 2,450,000 shares
- Largest Print: 500,000 shares at $915.50

TradingView Signals (Last 24h):
- Signal #1: RSI crossed above 30 (bullish reversal)
- Signal #2: MACD golden cross (bullish)

Market Sentiment:
- Overall: BULLISH
- Flow Score: 78/100
- Put/Call Ratio: 0.45
```

## 🔑 API Keys Required

1. **ALPHA_VANTAGE_API_KEY** - For fundamentals & news (free tier available)
2. **UNUSUAL_WHALES_API_KEY** - For options flow (subscription required)
3. **OPENAI_API_KEY** - Optional if using vLLM exclusively
4. **TRADINGVIEW_WEBHOOK_SECRET** - Optional security token

## 🎯 Use Cases

### 1. Institutional Activity Detection
Identify when smart money is positioning in a stock through large options trades and dark pool activity.

### 2. Chart Pattern Confirmation
Combine technical signals from TradingView with fundamental and options flow analysis.

### 3. Risk Assessment
Use options positioning to gauge market sentiment and potential volatility.

### 4. Event-Driven Trading
Detect when institutions are positioning ahead of earnings or major events.

### 5. Contrarian Signals
Identify when options flow contradicts price action (potential reversals).

## 🔒 Security Considerations

1. **API Keys**: Store in `.env`, never commit to git
2. **Webhook Secret**: Set `TRADINGVIEW_WEBHOOK_SECRET` for authentication
3. **Firewall**: Only expose webhook endpoint, not vLLM server
4. **HTTPS**: Use HTTPS for webhook endpoint (via ngrok or rdy-gateway)
5. **Rate Limits**: Respect API rate limits to avoid bans

## 📈 Performance Tips

### vLLM Optimization
- Use tensor parallelism for large models: `--tensor-parallel-size 2`
- Enable quantization for memory: `--quantization awq`
- Monitor GPU usage: `watch -n 1 nvidia-smi`

### Data Caching
- Unusual Whales data is cached to reduce API calls
- Alpha Vantage has built-in caching
- TradingView signals stored locally

### Faster Execution
- Reduce debate rounds: `config["max_debate_rounds"] = 1`
- Use smaller models for quick_think_llm
- Disable analysts you don't need

## 🐛 Troubleshooting

### Common Issues

1. **vLLM Connection Failed**
   ```bash
   # Check if server is running
   curl http://10.10.10.20:8000/v1/models
   
   # Fallback to OpenAI
   config["backend_url"] = "https://api.openai.com/v1"
   ```

2. **Unusual Whales 401 Error**
   - Verify API key is correct
   - Check subscription is active

3. **TradingView Webhooks Not Received**
   - Verify webhook server is running
   - Check ngrok is active
   - Test with curl first

4. **Out of GPU Memory**
   - Use smaller model (7B instead of 70B)
   - Enable quantization
   - Reduce batch size

## 🔄 Next Steps

1. **Backtest** - Test strategies on historical data
2. **Paper Trade** - Connect to paper trading account
3. **Monitor** - Set up Grafana dashboards on rdy-observe
4. **Optimize** - Fine-tune analyst prompts and debate rounds
5. **Scale** - Add more analysts or data sources

## 📚 Documentation

- **Quick Start**: [QUICKSTART.md](./QUICKSTART.md) - Get running in 10 minutes
- **Full Guide**: [INTEGRATION_GUIDE.md](./INTEGRATION_GUIDE.md) - Detailed setup
- **Example**: [example_vllm_unusualwhales_tradingview.py](./example_vllm_unusualwhales_tradingview.py)
- **Original README**: [README.md](./README.md) - TradingAgents framework

## 🤝 Support

- **TradingAgents**: [GitHub Issues](https://github.com/TauricResearch/TradingAgents/issues)
- **vLLM**: [Documentation](https://docs.vllm.ai/)
- **Unusual Whales**: [API Docs](https://docs.unusualwhales.com/)
- **TradingView**: [Webhook Guide](https://www.tradingview.com/support/solutions/43000529348)

## 📝 License

This integration follows the same license as TradingAgents. See [LICENSE](./LICENSE) for details.

---

## Summary Checklist

- ✅ vLLM server integration (OpenAI-compatible)
- ✅ Unusual Whales API client with full feature set
- ✅ TradingView webhook receiver and signal storage
- ✅ Options Flow Analyst combining all new data sources
- ✅ LangChain tool wrappers for all new features
- ✅ Configuration examples for your Rdy network
- ✅ Complete documentation and quick start guide
- ✅ Working example script
- ✅ Error handling and fallback mechanisms

**Status**: ✅ Integration Complete and Ready to Use!

---

**Happy Trading! 🚀📈🐋**
