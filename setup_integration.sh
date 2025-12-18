#!/bin/bash

# TradingAgents Integration Setup Script
# Automates the setup of TradingView, Unusual Whales, and vLLM integration

set -e  # Exit on error

echo "=========================================="
echo "TradingAgents Integration Setup"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Check if running in correct directory
if [ ! -f "requirements.txt" ]; then
    print_error "Please run this script from the TradingAgents root directory"
    exit 1
fi

print_info "Step 1: Installing dependencies..."
pip install -r requirements.txt
pip install flask python-dotenv
print_success "Dependencies installed"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    print_info "Step 2: Creating .env file..."
    cp .env.example .env
    print_success ".env file created"
    print_info "Please edit .env and add your API keys:"
    echo "  - ALPHA_VANTAGE_API_KEY"
    echo "  - UNUSUAL_WHALES_API_KEY"
    echo "  - OPENAI_API_KEY (or configure vLLM)"
else
    print_success "Step 2: .env file already exists"
fi

# Create data cache directories
print_info "Step 3: Creating data cache directories..."
mkdir -p tradingagents/dataflows/data_cache/tradingview
mkdir -p tradingagents/dataflows/data_cache/unusual_whales
print_success "Cache directories created"

# Test imports
print_info "Step 4: Testing imports..."
python -c "
from tradingagents.dataflows.tradingview import get_tradingview_signals
from tradingagents.dataflows.unusual_whales import UnusualWhalesAPI
from tradingagents.agents.analysts.options_flow_analyst import create_options_flow_analyst
print('All imports successful!')
" 2>&1
if [ $? -eq 0 ]; then
    print_success "All imports working"
else
    print_error "Import test failed. Check your installation."
    exit 1
fi

# Check for API keys
print_info "Step 5: Checking API keys..."
if ! grep -q "^ALPHA_VANTAGE_API_KEY=.*[a-zA-Z0-9]" .env; then
    print_error "ALPHA_VANTAGE_API_KEY not set in .env"
    echo "  Get a free key at: https://www.alphavantage.co/support/#api-key"
fi

if ! grep -q "^UNUSUAL_WHALES_API_KEY=.*[a-zA-Z0-9]" .env; then
    print_error "UNUSUAL_WHALES_API_KEY not set in .env"
    echo "  Get a key at: https://unusualwhales.com/"
fi

if ! grep -q "^OPENAI_API_KEY=.*[a-zA-Z0-9]" .env; then
    print_info "OPENAI_API_KEY not set (OK if using vLLM)"
fi

echo ""
echo "=========================================="
echo "Setup Summary"
echo "=========================================="
print_success "Core installation complete!"
echo ""
echo "Next steps:"
echo ""
echo "1. Configure API keys in .env file:"
echo "   nano .env"
echo ""
echo "2. Start TradingView webhook server:"
echo "   python tradingview_webhook_server.py"
echo ""
echo "3. (Optional) Set up vLLM server on rdy-vllm (10.10.10.20):"
echo "   ssh samau@10.10.10.20"
echo "   # Follow instructions in INTEGRATION_GUIDE.md"
echo ""
echo "4. Run the example:"
echo "   python example_vllm_unusualwhales_tradingview.py"
echo ""
echo "5. Read the docs:"
echo "   - QUICKSTART.md (10-minute guide)"
echo "   - INTEGRATION_GUIDE.md (detailed setup)"
echo "   - INTEGRATION_SUMMARY.md (overview)"
echo ""
echo "=========================================="
echo ""

# Offer to open editor for .env
read -p "Would you like to edit .env now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    ${EDITOR:-nano} .env
fi

print_success "Setup complete! Happy trading! 🚀"
