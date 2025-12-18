# TradingAgents Integration Guide
## TradingView, Unusual Whales & vLLM Server

This guide explains how to integrate TradingView chart signals, Unusual Whales options flow data, and your local vLLM server with the TradingAgents framework.

---

## Table of Contents
1. [Overview](#overview)
2. [vLLM Server Setup](#vllm-server-setup)
3. [Unusual Whales Integration](#unusual-whales-integration)
4. [TradingView Webhook Setup](#tradingview-webhook-setup)
5. [Running the Complete System](#running-the-complete-system)
6. [Architecture](#architecture)

---

## Overview

### What's New?

This integration adds three powerful capabilities to TradingAgents:

1. **🖥️ vLLM Local Inference** - Run LLMs locally on your GPU server (rdy-vllm) instead of using OpenAI API
2. **🐋 Unusual Whales Data** - Access institutional options flow, dark pool trades, and market sentiment
3. **📊 TradingView Signals** - Incorporate your custom TradingView chart alerts into trading decisions

### New Components

```
tradingagents/
├── dataflows/
│   ├── tradingview.py              # TradingView webhook data handler
│   ├── unusual_whales.py           # Unusual Whales API client
│   └── interface.py                # Updated with new vendors
├── agents/
│   ├── analysts/
│   │   └── options_flow_analyst.py # NEW: Options & TradingView analyst
│   └── utils/
│       ├── options_flow_tools.py   # Options flow tools
│       └── tradingview_tools.py    # TradingView signal tools
└── tradingview_webhook_server.py   # Webhook receiver server
```

---

## vLLM Server Setup

### Prerequisites

Your `rdy-vllm` server (VM 101) has dual RTX 6000 GPUs. Perfect for running large language models locally!

### 1. Install vLLM on rdy-vllm

SSH into your vLLM server:

```bash
ssh samau@10.10.10.20  # or via Tailscale: ssh samau@100.115.36.67
```

Install vLLM:

```bash
# Set proxy for internet access (required on internal network)
export http_proxy="http://10.10.10.1:7890"
export https_proxy="http://10.10.10.1:7890"

# Install vLLM
pip install vllm

# Or with specific CUDA version
pip install vllm==0.3.1
```

### 2. Download a Model

Download a model suitable for financial analysis. Recommended options:

```bash
# Option 1: Llama 3.1 70B (requires ~140GB VRAM - may need quantization)
huggingface-cli download meta-llama/Llama-3.1-70B-Instruct

# Option 2: Llama 3.1 8B (fits on one GPU, ~16GB VRAM)
huggingface-cli download meta-llama/Llama-3.1-8B-Instruct

# Option 3: Mistral 7B (lightweight, good performance)
huggingface-cli download mistralai/Mistral-7B-Instruct-v0.3
```

### 3. Start vLLM Server

Create a systemd service for automatic startup:

```bash
sudo nano /etc/systemd/system/vllm.service
```

Add this configuration:

```ini
[Unit]
Description=vLLM OpenAI-Compatible Server
After=network.target

[Service]
Type=simple
User=samau
WorkingDirectory=/home/samau
Environment="CUDA_VISIBLE_DEVICES=0,1"
Environment="http_proxy=http://10.10.10.1:7890"
Environment="https_proxy=http://10.10.10.1:7890"
ExecStart=/usr/local/bin/python -m vllm.entrypoints.openai.api_server \
    --model meta-llama/Llama-3.1-70B-Instruct \
    --host 0.0.0.0 \
    --port 8000 \
    --tensor-parallel-size 2
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start the service:

```bash
sudo systemctl enable vllm
sudo systemctl start vllm
sudo systemctl status vllm
```

### 4. Test vLLM Server

From your workspace (or any machine on the network):

```bash
curl http://10.10.10.20:8000/v1/models

# Or via Tailscale
curl http://100.115.36.67:8000/v1/models
```

Test a completion:

```bash
curl http://10.10.10.20:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "meta-llama/Llama-3.1-70B-Instruct",
    "messages": [{"role": "user", "content": "What are key factors in analyzing stock options flow?"}],
    "temperature": 0.7,
    "max_tokens": 200
  }'
```

### 5. Configure TradingAgents to Use vLLM

Update your `.env` file:

```bash
VLLM_BASE_URL=http://10.10.10.20:8000/v1
VLLM_MODEL_NAME=meta-llama/Llama-3.1-70B-Instruct
```

In your Python code:

```python
from tradingagents.default_config import DEFAULT_CONFIG

config = DEFAULT_CONFIG.copy()
config["llm_provider"] = "openai"  # vLLM uses OpenAI-compatible API
config["backend_url"] = "http://10.10.10.20:8000/v1"
config["deep_think_llm"] = "meta-llama/Llama-3.1-70B-Instruct"
config["quick_think_llm"] = "meta-llama/Llama-3.1-70B-Instruct"
```

---

## Unusual Whales Integration

### 1. Get API Key

1. Sign up at [unusualwhales.com](https://unusualwhales.com/)
2. Subscribe to API access
3. Get your API key from the dashboard

### 2. Configure API Key

Add to your `.env` file:

```bash
UNUSUAL_WHALES_API_KEY=your_api_key_here
```

### 3. Available Data

The Unusual Whales integration provides:

- **Options Flow**: Large unusual options trades indicating institutional positioning
- **Dark Pool Data**: Off-exchange block trades
- **Insider Trades**: SEC-reported insider transactions
- **Congress Trades**: Congressional stock trades
- **Market Sentiment**: Overall options flow sentiment and put/call ratios

### 4. Using Unusual Whales Data

The data is automatically available through the Options Flow Analyst:

```python
# Enable the options_flow analyst
selected_analysts = ["market", "social", "news", "fundamentals", "options_flow"]

ta = TradingAgentsGraph(selected_analysts=selected_analysts, config=config)
```

Manual usage:

```python
from tradingagents.dataflows.unusual_whales import (
    get_unusual_whales_options_flow,
    get_unusual_whales_darkpool,
    get_unusual_whales_market_sentiment
)

# Get options flow for a ticker
options_data = get_unusual_whales_options_flow("AAPL", limit=50)
print(options_data)

# Get dark pool activity
darkpool_data = get_unusual_whales_darkpool("AAPL", date="2024-05-10")
print(darkpool_data)

# Get sentiment analysis
sentiment = get_unusual_whales_market_sentiment("AAPL")
print(sentiment)
```

---

## TradingView Webhook Setup

### 1. Start the Webhook Server

The webhook server receives alerts from TradingView:

```bash
# Install Flask
pip install flask

# Start the webhook server
python tradingview_webhook_server.py
```

The server will run on `http://localhost:5000`

### 2. Expose to Internet (for TradingView to reach it)

Since TradingView needs to send webhooks from the internet, you need to expose your server:

**Option A: Using ngrok (easiest for testing)**

```bash
# Install ngrok
brew install ngrok  # Mac
# or download from https://ngrok.com

# Expose your webhook server
ngrok http 5000
```

Copy the HTTPS URL provided by ngrok (e.g., `https://abc123.ngrok.io`)

**Option B: Using your Gateway (rdy-gateway)**

Configure a reverse proxy on your `rdy-gateway` (VM 100) to forward webhooks:

```nginx
# /etc/nginx/sites-available/tradingview-webhook
server {
    listen 80;
    server_name tradingview.yourdomain.com;
    
    location /webhook {
        proxy_pass http://10.10.10.21:5000/webhook;  # rdyorchestrator or wherever you run it
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 3. Configure TradingView Alerts

1. Open TradingView and create a chart alert
2. In the "Notifications" tab, check "Webhook URL"
3. Enter your webhook URL: `https://your-ngrok-url.ngrok.io/webhook`
4. Set the alert message to JSON format:

```json
{
    "ticker": "{{ticker}}",
    "action": "{{strategy.order.action}}",
    "price": {{close}},
    "time": "{{time}}",
    "timeframe": "{{interval}}",
    "strategy": "My RSI Strategy",
    "indicators": {
        "rsi": {{plot_0}},
        "macd": {{plot_1}}
    },
    "message": "RSI crossed threshold"
}
```

**TradingView Variables:**
- `{{ticker}}` - Symbol
- `{{close}}` - Close price
- `{{time}}` - Timestamp
- `{{interval}}` - Timeframe (1m, 5m, 1h, etc.)
- `{{strategy.order.action}}` - buy/sell
- `{{plot_0}}`, `{{plot_1}}` - Custom indicator values

### 4. Test the Webhook

```bash
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "ticker": "AAPL",
    "action": "buy",
    "price": 178.50,
    "timeframe": "1h",
    "strategy": "Test Strategy"
  }'
```

### 5. View Stored Signals

Retrieve signals via API:

```bash
curl http://localhost:5000/signals/AAPL?hours=24
```

Or in Python:

```python
from tradingagents.dataflows.tradingview import get_tradingview_signals

signals = get_tradingview_signals("AAPL", hours=24)
print(signals)
```

---

## Running the Complete System

### Step-by-Step Execution

1. **Start vLLM Server** (on rdy-vllm)
   ```bash
   ssh samau@10.10.10.20
   sudo systemctl start vllm
   ```

2. **Start TradingView Webhook Server** (on rdyorchestrator or your workspace)
   ```bash
   python tradingview_webhook_server.py
   ```

3. **Expose Webhook to Internet** (if using ngrok)
   ```bash
   ngrok http 5000
   ```

4. **Configure Environment Variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   nano .env
   ```

5. **Run the Integration Example**
   ```bash
   python example_vllm_unusualwhales_tradingview.py
   ```

### Example Configuration

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

config = DEFAULT_CONFIG.copy()

# vLLM configuration
config["llm_provider"] = "openai"
config["backend_url"] = "http://10.10.10.20:8000/v1"
config["deep_think_llm"] = "meta-llama/Llama-3.1-70B-Instruct"
config["quick_think_llm"] = "meta-llama/Llama-3.1-70B-Instruct"

# Data vendors
config["data_vendors"] = {
    "core_stock_apis": "yfinance",
    "technical_indicators": "yfinance",
    "fundamental_data": "alpha_vantage",
    "news_data": "alpha_vantage",
    "options_flow_data": "unusual_whales",
    "trading_signals": "tradingview",
}

# Include all analysts
selected_analysts = ["market", "social", "news", "fundamentals", "options_flow"]

# Initialize and run
ta = TradingAgentsGraph(selected_analysts=selected_analysts, debug=True, config=config)
final_state, decision = ta.propagate("NVDA", "2024-05-10")
```

---

## Architecture

### Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     TradingAgents System                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────┐   │
│  │   vLLM       │     │ TradingView  │     │   Unusual    │   │
│  │   Server     │────▶│   Webhooks   │────▶│   Whales     │   │
│  │ (10.10.10.20)│     │  Receiver    │     │     API      │   │
│  └──────────────┘     └──────────────┘     └──────────────┘   │
│         │                     │                     │           │
│         ▼                     ▼                     ▼           │
│  ┌────────────────────────────────────────────────────────┐    │
│  │            TradingAgentsGraph Orchestrator            │    │
│  └────────────────────────────────────────────────────────┘    │
│         │                                                       │
│         ▼                                                       │
│  ┌────────────────────────────────────────────────────────┐    │
│  │                  Analyst Team                          │    │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────────────┐    │    │
│  │  │ Market   │  │  News    │  │  Options Flow    │    │    │
│  │  │ Analyst  │  │ Analyst  │  │     Analyst      │    │    │
│  │  └──────────┘  └──────────┘  └──────────────────┘    │    │
│  │  ┌──────────┐  ┌──────────┐                          │    │
│  │  │  Social  │  │Fundament-│                          │    │
│  │  │ Analyst  │  │als Analyst│                          │    │
│  │  └──────────┘  └──────────┘                          │    │
│  └────────────────────────────────────────────────────────┘    │
│         │                                                       │
│         ▼                                                       │
│  ┌────────────────────────────────────────────────────────┐    │
│  │            Research & Risk Teams                       │    │
│  │  (Bull/Bear Researchers + Risk Debators)              │    │
│  └────────────────────────────────────────────────────────┘    │
│         │                                                       │
│         ▼                                                       │
│  ┌────────────────────────────────────────────────────────┐    │
│  │               Trader & Portfolio Manager               │    │
│  └────────────────────────────────────────────────────────┘    │
│         │                                                       │
│         ▼                                                       │
│     BUY / HOLD / SELL                                          │
└─────────────────────────────────────────────────────────────────┘
```

### Component Communication

1. **TradingView** sends chart alerts via webhook → Stored locally
2. **Unusual Whales API** provides options/dark pool data on demand
3. **vLLM Server** processes all LLM requests locally on GPU
4. **Options Flow Analyst** aggregates TradingView + Unusual Whales data
5. **All analysts** contribute reports → Research team debates
6. **Trader** makes final decision → Risk team evaluates → Final signal

---

## Troubleshooting

### vLLM Issues

**Server won't start:**
```bash
# Check GPU availability
nvidia-smi

# Check logs
sudo journalctl -u vllm -f

# Test CUDA
python -c "import torch; print(torch.cuda.is_available())"
```

**Out of memory:**
- Use a smaller model (7B instead of 70B)
- Enable quantization: `--quantization awq`
- Reduce tensor parallel size

### Unusual Whales Issues

**401 Authentication error:**
- Verify your API key is correct
- Check if subscription is active

**Rate limit exceeded:**
- Reduce request frequency
- Upgrade API plan

### TradingView Webhook Issues

**Webhooks not received:**
- Check if webhook server is running
- Verify ngrok is active and URL is correct
- Check firewall rules
- Test with curl first

**Malformed webhook data:**
- Verify TradingView alert message is valid JSON
- Check TradingView variable syntax: `{{ticker}}` not `{ticker}`

---

## Best Practices

1. **Model Selection**: Choose vLLM model based on your GPU memory:
   - 8GB VRAM: 7B models
   - 24GB VRAM: 13B models
   - 48GB VRAM: 30B-70B models (with quantization)

2. **Data Freshness**: TradingView signals are time-sensitive. Process them quickly.

3. **API Rate Limits**: 
   - Unusual Whales: Cache results, don't request same data repeatedly
   - Alpha Vantage: Already has caching built-in

4. **Production Deployment**:
   - Use systemd for all services
   - Set up proper logging
   - Monitor GPU utilization on rdy-vllm
   - Use PM2 or similar for webhook server

5. **Security**:
   - Set `TRADINGVIEW_WEBHOOK_SECRET` for webhook authentication
   - Use HTTPS for webhook endpoint
   - Keep API keys in `.env`, never commit them

---

## Next Steps

1. **Backtest**: Test the system with historical data
2. **Live Paper Trading**: Connect to a paper trading account
3. **Monitoring**: Set up Grafana on rdy-observe to monitor the system
4. **Alerts**: Configure alerts for unusual patterns or errors
5. **Optimization**: Fine-tune debate rounds and analyst selection

---

## Support

- TradingAgents Issues: [GitHub Issues](https://github.com/TauricResearch/TradingAgents/issues)
- vLLM Documentation: [vLLM Docs](https://docs.vllm.ai/)
- Unusual Whales API: [API Docs](https://docs.unusualwhales.com/)
- TradingView Webhooks: [TradingView Help](https://www.tradingview.com/support/solutions/43000529348-i-want-to-know-more-about-webhooks/)

---

**Happy Trading! 🚀📈**
