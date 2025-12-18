"""
TradingView Webhook Server
Receives webhook notifications from TradingView alerts and stores them for analysis

Setup Instructions:
1. Install Flask: pip install flask
2. Run this server: python tradingview_webhook_server.py
3. Expose to internet (use ngrok or similar): ngrok http 5000
4. Configure TradingView alerts to send webhooks to: http://your-server-url/webhook

TradingView Alert Message Format:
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
    },
    "message": "Custom alert message"
}
"""

import os
import json
from datetime import datetime
from flask import Flask, request, jsonify
from tradingagents.dataflows.tradingview import save_tradingview_webhook

app = Flask(__name__)

# Configuration
WEBHOOK_SECRET = os.getenv("TRADINGVIEW_WEBHOOK_SECRET", "")  # Optional: For security
LOG_FILE = "tradingview_webhook_log.txt"


@app.route('/webhook', methods=['POST'])
def webhook():
    """
    Receive TradingView webhook alerts
    
    Example curl test:
    curl -X POST http://localhost:5000/webhook \
         -H "Content-Type: application/json" \
         -d '{"ticker":"AAPL","action":"buy","price":178.50}'
    """
    try:
        # Verify secret if configured
        if WEBHOOK_SECRET:
            provided_secret = request.headers.get('X-Webhook-Secret', '')
            if provided_secret != WEBHOOK_SECRET:
                app.logger.warning(f"Invalid webhook secret from IP: {request.remote_addr}")
                return jsonify({"error": "Unauthorized"}), 401
        
        # Get webhook data
        if request.is_json:
            webhook_data = request.get_json()
        else:
            # Handle form data or plain text
            webhook_data = request.form.to_dict() or request.data.decode('utf-8')
        
        # Log the raw webhook
        timestamp = datetime.now().isoformat()
        log_entry = {
            "timestamp": timestamp,
            "source_ip": request.remote_addr,
            "headers": dict(request.headers),
            "data": webhook_data
        }
        
        with open(LOG_FILE, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
        
        # Save to TradingView signal store
        filepath = save_tradingview_webhook(webhook_data)
        
        app.logger.info(f"Webhook received and saved: {filepath}")
        app.logger.info(f"Data: {json.dumps(webhook_data, indent=2)}")
        
        return jsonify({
            "status": "success",
            "message": "Webhook received",
            "timestamp": timestamp,
            "saved_to": filepath
        }), 200
        
    except Exception as e:
        app.logger.error(f"Error processing webhook: {str(e)}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }), 200


@app.route('/signals/<ticker>', methods=['GET'])
def get_signals(ticker):
    """
    Retrieve stored signals for a ticker
    
    Query parameters:
    - hours: Look back period in hours (default: 24)
    
    Example: GET /signals/AAPL?hours=48
    """
    try:
        from tradingagents.dataflows.tradingview import get_tradingview_signals
        
        hours = request.args.get('hours', 24, type=int)
        signals = get_tradingview_signals(ticker, hours=hours)
        
        return jsonify({
            "ticker": ticker,
            "hours": hours,
            "signals": signals
        }), 200
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route('/', methods=['GET'])
def index():
    """Landing page with instructions"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>TradingView Webhook Server</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
            code { background: #f4f4f4; padding: 2px 6px; border-radius: 3px; }
            pre { background: #f4f4f4; padding: 15px; border-radius: 5px; overflow-x: auto; }
            h1 { color: #333; }
            .endpoint { margin: 20px 0; padding: 15px; border-left: 4px solid #007bff; background: #f8f9fa; }
        </style>
    </head>
    <body>
        <h1>🚀 TradingView Webhook Server</h1>
        <p>Server is running and ready to receive TradingView alerts!</p>
        
        <div class="endpoint">
            <h3>POST /webhook</h3>
            <p>Send TradingView alerts to this endpoint</p>
            <p><strong>URL:</strong> <code>http://your-server:5000/webhook</code></p>
        </div>
        
        <div class="endpoint">
            <h3>GET /signals/{ticker}</h3>
            <p>Retrieve stored signals for a ticker</p>
            <p><strong>Example:</strong> <code>/signals/AAPL?hours=24</code></p>
        </div>
        
        <h2>TradingView Alert Setup</h2>
        <p>Configure your TradingView alert with this webhook URL and use this message format:</p>
        <pre>{
    "ticker": "{{ticker}}",
    "action": "{{strategy.order.action}}",
    "price": {{close}},
    "time": "{{time}}",
    "timeframe": "{{interval}}",
    "strategy": "My Strategy Name",
    "indicators": {
        "rsi": {{rsi}},
        "macd": {{macd}}
    }
}</pre>
        
        <h2>Test the Webhook</h2>
        <pre>curl -X POST http://localhost:5000/webhook \\
     -H "Content-Type: application/json" \\
     -d '{"ticker":"AAPL","action":"buy","price":178.50,"strategy":"Test"}'</pre>
    </body>
    </html>
    """
    return html


if __name__ == '__main__':
    print("=" * 60)
    print("TradingView Webhook Server Starting...")
    print("=" * 60)
    print(f"\nEndpoints:")
    print(f"  POST /webhook          - Receive TradingView alerts")
    print(f"  GET  /signals/<ticker> - Retrieve stored signals")
    print(f"  GET  /health           - Health check")
    print(f"\nServer running on: http://0.0.0.0:5000")
    print("\nTo expose to internet (for TradingView webhooks):")
    print("  ngrok http 5000")
    print("=" * 60)
    print()
    
    # Run the server
    # For production, use gunicorn or uwsgi
    app.run(host='0.0.0.0', port=5000, debug=True)
