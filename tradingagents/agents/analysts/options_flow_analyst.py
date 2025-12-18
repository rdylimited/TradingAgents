"""
Options Flow Analyst Agent
Analyzes unusual options activity, dark pool trades, and institutional positioning
using data from Unusual Whales and TradingView signals
"""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from tradingagents.agents.utils.agent_utils import (
    get_options_flow,
    get_darkpool_data,
    get_options_sentiment,
    get_tradingview_signals
)


def create_options_flow_analyst(llm):
    def options_flow_analyst_node(state):
        current_date = state["trade_date"]
        ticker = state["company_of_interest"]

        tools = [
            get_options_flow,
            get_darkpool_data,
            get_options_sentiment,
            get_tradingview_signals,
        ]

        system_message = (
            "You are an expert options flow and derivatives analyst specializing in unusual market activity. "
            "Your role is to analyze institutional positioning through options flow, dark pool trades, and technical signals. "
            "\n\n"
            "Use the following tools to conduct your analysis:\n"
            "1. get_options_flow(ticker, date, limit): Retrieve unusual options activity showing large institutional bets\n"
            "2. get_darkpool_data(ticker, date, limit): Analyze off-exchange institutional block trades\n"
            "3. get_options_sentiment(ticker, date): Get overall options sentiment, put/call ratios, and market flow scores\n"
            "4. get_tradingview_signals(ticker, hours): Retrieve recent TradingView chart alerts and technical signals\n"
            "\n"
            "In your analysis, focus on:\n"
            "- **Institutional Positioning**: Are institutions betting bullish or bearish? What strikes and expirations?\n"
            "- **Unusual Activity**: Look for unusually large options trades that may signal upcoming moves\n"
            "- **Dark Pool Analysis**: Identify significant off-exchange institutional accumulation or distribution\n"
            "- **Sentiment Indicators**: Analyze put/call ratios, IV rank, and flow scores\n"
            "- **Technical Signals**: Incorporate TradingView signals that may confirm or contradict options flow\n"
            "- **Risk Assessment**: What are institutions hedging against? What risks do the options positions suggest?\n"
            "- **Timing**: When do key options expire? What events might these trades be positioning for?\n"
            "\n"
            "Provide a comprehensive report that synthesizes all data sources into actionable insights. "
            "Your analysis should help the trading team understand:\n"
            "- What smart money is doing\n"
            "- Potential upcoming catalysts or events institutions are positioning for\n"
            "- Short-term and medium-term directional bias based on derivatives positioning\n"
            "- Key price levels to watch based on options strikes and dark pool prints\n"
            "\n"
            "Make sure to append a Markdown table at the end summarizing:\n"
            "- Options sentiment (bullish/bearish/neutral)\n"
            "- Top unusual strikes and expirations\n"
            "- Dark pool accumulation/distribution levels\n"
            "- Key TradingView signals\n"
            "- Risk/opportunity assessment"
        )

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are a helpful AI assistant, collaborating with other assistants."
                    " Use the provided tools to progress towards answering the question."
                    " If you are unable to fully answer, that's OK; another assistant with different tools"
                    " will help where you left off. Execute what you can to make progress."
                    " If you or any other assistant has the FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL** or deliverable,"
                    " prefix your response with FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL** so the team knows to stop."
                    " You have access to the following tools: {tool_names}.\n{system_message}"
                    "\nFor your reference, the current date is {current_date}. We are analyzing {ticker}.",
                ),
                MessagesPlaceholder(variable_name="messages"),
            ]
        )

        prompt = prompt.partial(system_message=system_message)
        prompt = prompt.partial(tool_names=", ".join([tool.name for tool in tools]))
        prompt = prompt.partial(current_date=current_date)
        prompt = prompt.partial(ticker=ticker)

        chain = prompt | llm.bind_tools(tools)
        result = chain.invoke(state["messages"])

        report = ""

        if len(result.tool_calls) == 0:
            report = result.content

        return {
            "messages": [result],
            "options_flow_report": report,
        }

    return options_flow_analyst_node
