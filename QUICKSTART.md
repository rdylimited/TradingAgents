# Quick Start Guide: TradingView + Unusual Whales + vLLM Integration

Get up and running in 10 minutes! 🚀

## Step 1: Install Dependencies

```bash
# Navigate to your workspace
cd /workspace

# Install requirements
pip install -r requirements.txt

# Install additional dependencies for webhook server
pip install flask
```

## Step 2: Configure Environment Variables

Create your `.env` file from the example:

```bash
cp .env.example .env
nano .env
```

Add your API keys:

```bash
# Required
OPENAI_API_KEY=sk-your-key-here                    # For initial testing
ALPHA_VANTAGE_API_KEY=your-alpha-vantage-key      # For fundamentals & news
UNUSUAL_WHALES_API_KEY=your-unusual-whales-key     # For options flow

# Optional (for TradingView webhook security)
TRADINGVIEW_WEBHOOK_SECRET=your-secret-here

# vLLM (update after setting up vLLM server)
VLLM_BASE_URL=http://10.10.10.20:8000/v1
VLLM_MODEL_NAME=meta-llama/Llama-3.1-70B-Instruct
```

## Step 3: Set Up vLLM Server (Optional - can use OpenAI initially)

On your `rdy-vllm` server (10.10.10.20):

```bash
# SSH into vLLM server
ssh samau@10.10.10.20

# Set proxy for downloads
export http_proxy="http://10.10.10.1:7890"
export https_proxy="http://10.10.10.1:7890"

# Install vLLM
pip install vllm

# Download a model (choose based on GPU memory)
# For 24GB VRAM per GPU (you have 2x):
huggingface-cli download meta-llama/Llama-3.1-8B-Instruct

# Start vLLM server
python -m vllm.entrypoints.openai.api_server \
    --model meta-llama/Llama-3.1-8B-Instruct \
    --host 0.0.0.0 \
    --port 8000

# Test it
curl http://10.10.10.20:8000/v1/models
```

## Step 4: Start TradingView Webhook Server

In a terminal window:

```bash
cd /workspace
python tradingview_webhook_server.py
```

This starts a webhook receiver on port 5000. Keep this running!

## Step 5: Test the Integration

### A. Test Without TradingView (Recommended First)

Run the example script with vLLM or OpenAI:

```bash
python example_vllm_unusualwhales_tradingview.py
```

This will:
- ✅ Connect to your vLLM server (or OpenAI as fallback)
- ✅ Fetch options flow from Unusual Whales
- ✅ Run all analysts including the new Options Flow Analyst
- ✅ Generate a trading decision

### B. Test TradingView Webhook

1. **Send a test webhook:**

```bash
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "ticker": "AAPL",
    "action": "buy",
    "price": 178.50,
    "timeframe": "1h",
    "strategy": "Test Strategy",
    "indicators": {"rsi": 35.5, "macd": 0.8}
  }'
```

2. **Verify the signal was stored:**

```bash
curl http://localhost:5000/signals/AAPL?hours=24
```

3. **Use signal in analysis:**

```python
from tradingagents.dataflows.tradingview import get_tradingview_signals

signals = get_tradingview_signals("AAPL", hours=24)
print(signals)
```

### C. Set Up Real TradingView Alerts

1. **Expose webhook to internet:**

```bash
# Install ngrok if not installed
brew install ngrok  # Mac
# or: wget https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.tgz

# Expose your webhook server
ngrok http 5000
```

Copy the HTTPS URL (e.g., `https://abc123.ngrok.io`)

2. **Configure TradingView Alert:**
   - Open TradingView chart
   - Create alert (clock icon)
   - Set your conditions
   - In "Notifications" tab, enable "Webhook URL"
   - URL: `https://abc123.ngrok.io/webhook`
   - Message:
   ```json
   {
     "ticker": "{{ticker}}",
     "action": "{{strategy.order.action}}",
     "price": {{close}},
     "timeframe": "{{interval}}",
     "strategy": "My Strategy Name"
   }
   ```

## Step 6: Run Full Analysis

Create a simple test script:

```python
# test_integration.py
from dotenv import load_dotenv
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

load_dotenv()

config = DEFAULT_CONFIG.copy()

# Use vLLM or OpenAI
config["llm_provider"] = "openai"
config["backend_url"] = "http://10.10.10.20:8000/v1"  # vLLM
# Or: config["backend_url"] = "https://api.openai.com/v1"  # OpenAI

config["deep_think_llm"] = "meta-llama/Llama-3.1-8B-Instruct"
config["quick_think_llm"] = "meta-llama/Llama-3.1-8B-Instruct"

# Enable all data sources
config["data_vendors"] = {
    "core_stock_apis": "yfinance",
    "technical_indicators": "yfinance",
    "fundamental_data": "alpha_vantage",
    "news_data": "alpha_vantage",
    "options_flow_data": "unusual_whales",
    "trading_signals": "tradingview",
}

# Include all analysts
ta = TradingAgentsGraph(
    selected_analysts=["market", "social", "news", "fundamentals", "options_flow"],
    debug=True,
    config=config
)

# Analyze
final_state, decision = ta.propagate("NVDA", "2024-05-10")

print("\n" + "="*80)
print("FINAL DECISION:", decision)
print("="*80)
```

Run it:

```bash
python test_integration.py
```

## Quick Troubleshooting

### vLLM not connecting?

```bash
# Check if vLLM is running
curl http://10.10.10.20:8000/v1/models

# If not, fallback to OpenAI temporarily
config["backend_url"] = "https://api.openai.com/v1"
config["deep_think_llm"] = "gpt-4o-mini"
```

### Unusual Whales API errors?

```bash
# Test your API key
python -c "
import os
from tradingagents.dataflows.unusual_whales import get_unusual_whales_options_flow
os.environ['UNUSUAL_WHALES_API_KEY'] = 'your-key'
print(get_unusual_whales_options_flow('AAPL', limit=5))
"
```

### TradingView webhooks not arriving?

```bash
# Test locally first
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{"ticker":"TEST","action":"buy"}'

# Check webhook server logs
# They appear in the terminal where you ran tradingview_webhook_server.py
```

## What's Next?

1. **Read the full guide**: See [INTEGRATION_GUIDE.md](./INTEGRATION_GUIDE.md) for details
2. **Customize analysts**: Modify prompts in `tradingagents/agents/analysts/`
3. **Backtest**: Use historical dates to test strategies
4. **Monitor**: Set up logging and monitoring on rdy-observe
5. **Production**: Deploy with systemd services (see guide)

## System Architecture

```
Your Network:
┌─────────────────────────────────────────────────────────┐
│  rdy-gateway (100)                                      │
│  ├─ Proxy: 10.10.10.1:7890                            │
│  └─ Routes external webhooks to internal services      │
└─────────────────────────────────────────────────────────┘
           │
           ├─────────────────────────────────────┐
           │                                     │
┌──────────▼─────────────┐          ┌───────────▼──────────┐
│  rdy-vllm (101)        │          │  rdyorchestrator     │
│  10.10.10.20:8000      │          │  (104) 10.10.10.21   │
│  ┌──────────────────┐  │          │  ┌─────────────────┐ │
│  │ vLLM Server      │  │          │  │ TradingAgents   │ │
│  │ Llama 3.1 70B    │◄─┼──────────┼─►│ Framework       │ │
│  │ 2x RTX 6000      │  │          │  │ + Webhook Svr   │ │
│  └──────────────────┘  │          │  └─────────────────┘ │
└────────────────────────┘          └─────────────────────┘
                                              │
                                              ├─► Unusual Whales API
                                              ├─► Alpha Vantage API
                                              └─► TradingView (via webhook)
```

## Pro Tips

1. **Start Simple**: Use OpenAI API first, then migrate to vLLM
2. **Monitor GPU**: Watch GPU memory on rdy-vllm: `watch -n 1 nvidia-smi`
3. **Cache Data**: Unusual Whales data doesn't change frequently - results are cached
4. **Test Dates**: Use past dates for backtesting: `ta.propagate("NVDA", "2024-01-15")`
5. **Debate Rounds**: Start with 1 round, increase for deeper analysis

## Need Help?

- Check logs: Most issues show clear error messages
- Test components individually: vLLM → Unusual Whales → TradingView
- Use the example scripts: They have working configurations
- Review the full guide: [INTEGRATION_GUIDE.md](./INTEGRATION_GUIDE.md)

---

**You're all set! Happy trading! 🎯📈**
