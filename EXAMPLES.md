# Jarvis AI System - Code Examples

## Table of Contents
1. [Basic Usage](#basic-usage)
2. [AI Engine Examples](#ai-engine-examples)
3. [Memory System Examples](#memory-system-examples)
4. [Trading Operations](#trading-operations)
5. [Custom Integrations](#custom-integrations)
6. [Advanced Scenarios](#advanced-scenarios)

---

## Basic Usage

### Running Jarvis

```python
# main.py
from jarvis import JarvisSystem

# Initialize system
jarvis = JarvisSystem(headless=False)  # GUI mode

# Connect to services
jarvis.connect_mt5()
jarvis.connect_google_sheets()

# Run
jarvis.run()
```

### CLI Mode

```bash
# Interactive CLI
python main.py --cli

# With specific provider
python main.py --cli --provider anthropic
```

---

## AI Engine Examples

### 1. Basic Chat

```python
import asyncio
from jarvis.core.ai_engine import AIEngine
from jarvis.core.config import settings

async def basic_chat():
    # Initialize AI engine
    ai = AIEngine(provider="openai")

    # Simple chat
    response = await ai.chat(
        user_message="What's the current market sentiment?",
        temperature=0.7
    )

    print(response)

asyncio.run(basic_chat())
```

### 2. Streaming Responses

```python
async def streaming_chat():
    ai = AIEngine(provider="anthropic")

    async for chunk in ai.stream_chat(
        user_message="Analyze EURUSD trends",
        temperature=0.5
    ):
        print(chunk, end="", flush=True)

    print()  # New line

asyncio.run(streaming_chat())
```

### 3. Switch AI Providers

```python
async def multi_provider():
    ai = AIEngine(provider="openai")

    # Get GPT-4 response
    gpt_response = await ai.chat("Analyze gold market")
    print(f"GPT-4: {gpt_response}")

    # Switch to Claude
    ai.switch_provider("anthropic")

    # Get Claude response
    claude_response = await ai.chat("Analyze gold market")
    print(f"Claude: {claude_response}")

asyncio.run(multi_provider())
```

### 4. Custom System Prompt

```python
async def custom_prompt():
    ai = AIEngine()

    system_prompt = """You are a conservative trading advisor.
    Always prioritize capital preservation over profit.
    Never recommend risky trades."""

    response = await ai.chat(
        user_message="Should I go all-in on this trade?",
        system_prompt=system_prompt
    )

    print(response)

asyncio.run(custom_prompt())
```

---

## Memory System Examples

### 1. Store and Retrieve Knowledge

```python
from jarvis.core.memory import MemorySystem
from jarvis.core.ai_engine import AIEngine

async def knowledge_base():
    ai = AIEngine()
    memory = MemorySystem()

    # Store trading wisdom
    await memory.store_knowledge(
        knowledge_text="EURUSD typically has low volatility during Asian session",
        embedding_fn=ai.get_embedding,
        category="trading_tips"
    )

    await memory.store_knowledge(
        knowledge_text="Gold (XAUUSD) correlates inversely with USD strength",
        embedding_fn=ai.get_embedding,
        category="correlations"
    )

    # Search for relevant knowledge
    results = await memory.search_similar(
        query="When should I trade EUR?",
        embedding_fn=ai.get_embedding,
        collection_name="knowledge",
        n_results=3
    )

    for doc, distance, meta in results:
        print(f"[Relevance: {1-distance:.2f}] {doc}")

asyncio.run(knowledge_base())
```

### 2. Store Trading Decisions

```python
from jarvis.models.schemas import Decision, DecisionType, ConfidenceLevel

async def log_decisions():
    ai = AIEngine()
    memory = MemorySystem()

    # Create decision
    decision = Decision(
        decision_type=DecisionType.TRADE,
        description="Buy EURUSD based on trend analysis",
        confidence=ConfidenceLevel.HIGH,
        reasoning="Strong uptrend, bullish indicators, low risk",
        recommended_actions=["Open buy position", "Set stop loss at 1.0850"],
        risk_level="low"
    )

    # Store in memory
    await memory.store_decision(
        decision=decision,
        embedding_fn=ai.get_embedding,
        metadata={"symbol": "EURUSD"}
    )

    print("Decision logged to memory")

asyncio.run(log_decisions())
```

### 3. Contextual Retrieval

```python
from jarvis.core.memory import ContextManager

async def contextual_analysis():
    ai = AIEngine()
    memory = MemorySystem()
    context_mgr = ContextManager(memory, ai)

    # Build context for a query
    context = await context_mgr.build_context(
        query="Should I trade gold now?",
        include_history=True,
        max_context_items=5
    )

    # Use context in AI prompt
    response = await ai.chat(
        user_message=f"Based on this context:\n{context}\n\nShould I trade gold now?",
        temperature=0.4
    )

    print(response)

asyncio.run(contextual_analysis())
```

---

## Trading Operations

### 1. MT5 Integration

```python
from jarvis.collectors.mt_collector import MT5Collector

def mt5_operations():
    # Connect to MT5
    with MT5Collector() as mt5:
        # Get account info
        account = mt5.get_account_info()
        print(f"Balance: ${account['balance']:.2f}")
        print(f"Equity: ${account['equity']:.2f}")

        # Get current price
        market_data = mt5.get_market_data("EURUSD")
        print(f"EURUSD: {market_data.bid}/{market_data.ask}")

        # Get positions
        positions = mt5.get_positions()
        for pos in positions:
            print(f"{pos.symbol}: {pos.action.value} {pos.volume} @ {pos.price}")

        # Get historical data
        history = mt5.get_historical_data("EURUSD", count=100)
        print(f"Retrieved {len(history)} historical bars")

mt5_operations()
```

### 2. Automated Trading Decision

```python
async def automated_decision():
    ai = AIEngine()
    memory = MemorySystem()
    decision_engine = DecisionEngine(ai, memory)

    # Get MT5 data
    with MT5Collector() as mt5:
        account = mt5.get_account_info()
        positions = mt5.get_positions()
        market_data = mt5.get_market_data("EURUSD")

        # Evaluate trade opportunity
        decision = await decision_engine.evaluate_trade_opportunity(
            symbol="EURUSD",
            action=TradeAction.BUY,
            current_price=market_data.ask,
            account_info=account,
            open_positions=positions
        )

        print(f"Decision: {decision.description}")
        print(f"Confidence: {decision.confidence.value}")
        print(f"Risk Level: {decision.risk_level}")
        print(f"Reasoning: {decision.reasoning}")
        print(f"Actions: {', '.join(decision.recommended_actions)}")

asyncio.run(automated_decision())
```

### 3. Risk Assessment

```python
async def check_risk():
    ai = AIEngine()
    memory = MemorySystem()
    decision_engine = DecisionEngine(ai, memory)

    with MT5Collector() as mt5:
        account = mt5.get_account_info()
        positions = mt5.get_positions()
        history = mt5.get_history_deals(days=1)

        # Assess risk
        risk = await decision_engine.assess_risk(
            account_info=account,
            open_positions=positions,
            recent_trades=history
        )

        print(f"Risk Level: {risk.overall_risk.value}")
        print(f"Exposure: {risk.exposure_percent:.2f}%")
        print(f"Daily P&L: ${risk.daily_pnl:.2f} ({risk.daily_pnl_percent:.2f}%)")

        if risk.warnings:
            print("\nWarnings:")
            for warning in risk.warnings:
                print(f"  - {warning}")

        if risk.recommendations:
            print("\nRecommendations:")
            for rec in risk.recommendations:
                print(f"  - {rec}")

asyncio.run(check_risk())
```

### 4. Execute Trade

```python
from jarvis.engine.executor import CommandExecutor
from jarvis.models.schemas import Command, CommandType

async def execute_trade():
    executor = CommandExecutor(
        mt5_collector=MT5Collector(),
        decision_engine=DecisionEngine(AIEngine(), MemorySystem())
    )

    # Create trade command
    command = Command(
        command_type=CommandType.OPEN_TRADE,
        parameters={
            "symbol": "EURUSD",
            "action": "buy",
            "volume": 0.01,
            "stop_loss": 1.0850,
            "take_profit": 1.0950
        },
        user_message="Open buy trade on EURUSD"
    )

    # Execute
    result = await executor.execute(command)

    if result.status.value == "success":
        print(f"Trade executed: {result.result}")
    else:
        print(f"Trade failed: {result.error}")

asyncio.run(execute_trade())
```

---

## Custom Integrations

### 1. Google Sheets Logging

```python
from jarvis.collectors.sheets_collector import GoogleSheetsCollector

def log_to_sheets():
    with GoogleSheetsCollector() as sheets:
        # Log trade
        sheets.log_trade(
            symbol="EURUSD",
            action="buy",
            volume=0.01,
            price=1.0900,
            profit=15.50
        )

        # Log decision
        sheets.log_decision(
            decision_type="trade",
            description="Buy EURUSD on trend",
            confidence="high"
        )

        # Update metrics
        sheets.update_performance_metrics(
            metrics={
                "total_trades": 100,
                "win_rate": 65.5,
                "profit": 1250.50
            }
        )

        print("Data logged to Google Sheets")

log_to_sheets()
```

### 2. Log Analysis

```python
from jarvis.collectors.log_collector import LogCollector
from datetime import datetime, timedelta

def analyze_logs():
    collector = LogCollector()

    # Get recent errors
    errors = collector.get_recent_errors(hours=24, max_errors=10)

    print(f"Found {len(errors)} errors in last 24 hours")
    for error in errors:
        print(f"[{error['timestamp']}] {error['message']}")

    # Search logs
    matches = collector.search_logs(
        query="trade.*failed",
        max_results=20
    )

    print(f"\nFound {len(matches)} failed trade logs")

    # Analyze patterns
    since = datetime.now() - timedelta(hours=24)
    entries = collector.collect_logs(since=since)
    analysis = collector.analyze_logs(entries)

    print(f"\nLog Analysis:")
    print(f"Total entries: {analysis['total_entries']}")
    print(f"By level: {analysis['by_level']}")
    print(f"Errors: {len(analysis['error_messages'])}")

analyze_logs()
```

---

## Advanced Scenarios

### 1. Multi-Symbol Analysis

```python
async def multi_symbol_analysis():
    ai = AIEngine()
    memory = MemorySystem()
    decision_engine = DecisionEngine(ai, memory)

    symbols = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]

    with MT5Collector() as mt5:
        for symbol in symbols:
            market_data = mt5.get_market_data(symbol)
            historical = mt5.get_historical_data(symbol, count=50)

            decision = await decision_engine.analyze_market(
                symbol=symbol,
                market_data={
                    "bid": market_data.bid,
                    "ask": market_data.ask,
                    "spread": market_data.spread
                },
                historical_data=historical
            )

            print(f"\n{symbol}:")
            print(f"  {decision.description}")
            print(f"  Confidence: {decision.confidence.value}")

asyncio.run(multi_symbol_analysis())
```

### 2. Portfolio Rebalancing

```python
async def portfolio_rebalance():
    ai = AIEngine()
    memory = MemorySystem()
    decision_engine = DecisionEngine(ai, memory)
    executor = CommandExecutor(
        mt5_collector=MT5Collector(),
        decision_engine=decision_engine
    )

    with MT5Collector() as mt5:
        positions = mt5.get_positions()
        account = mt5.get_account_info()

        # Assess current risk
        risk = await decision_engine.assess_risk(
            account_info=account,
            open_positions=positions
        )

        # If risk is high, close losing positions
        if risk.overall_risk.value in ["high", "critical"]:
            print("High risk detected. Closing losing positions...")

            for pos in positions:
                if pos.profit and pos.profit < -50:  # Losing more than $50
                    command = Command(
                        command_type=CommandType.CLOSE_TRADE,
                        parameters={"ticket": pos.ticket},
                        user_message=f"Close losing position {pos.ticket}"
                    )

                    result = await executor.execute(command)
                    print(f"Closed position {pos.ticket}: {result.status.value}")

asyncio.run(portfolio_rebalance())
```

### 3. Backtesting Integration

```python
async def backtest_strategy():
    ai = AIEngine()
    memory = MemorySystem()
    decision_engine = DecisionEngine(ai, memory)

    # Get historical data
    with MT5Collector() as mt5:
        history = mt5.get_historical_data("EURUSD", count=500)

    # Simulate decisions on historical data
    signals = []

    for i in range(50, len(history)):
        # Use past 50 bars for context
        context_data = history[i-50:i]
        current_bar = history[i]

        # Simulate market analysis
        decision = await decision_engine.analyze_market(
            symbol="EURUSD",
            market_data={
                "bid": current_bar['close'],
                "ask": current_bar['close'] + 0.0001,
                "spread": 0.0001
            },
            historical_data=context_data
        )

        if decision.confidence.value in ["high", "very_high"]:
            signals.append({
                "time": current_bar['time'],
                "price": current_bar['close'],
                "decision": decision.description
            })

    print(f"Generated {len(signals)} trading signals")
    for signal in signals[:5]:  # Show first 5
        print(f"{signal['time']}: {signal['decision']} @ {signal['price']}")

asyncio.run(backtest_strategy())
```

### 4. Custom Command Handler

```python
from jarvis.models.schemas import CommandType

# Extend CommandType
class CustomCommandType:
    TELEGRAM_ALERT = "telegram_alert"

async def custom_command():
    executor = CommandExecutor()

    # Add custom handler
    async def _execute_telegram_alert(params):
        message = params.get("message", "Alert!")
        # Your Telegram integration here
        print(f"Sending Telegram: {message}")
        return {"status": "sent", "message": message}

    # Monkey-patch executor (for demonstration)
    executor._execute_telegram_alert = _execute_telegram_alert

    # Use custom command
    command = Command(
        command_type="telegram_alert",
        parameters={"message": "EURUSD hit target!"},
        user_message="Send Telegram alert"
    )

    # This would need proper integration in the executor
    print("Custom command pattern demonstrated")

asyncio.run(custom_command())
```

### 5. Scheduled Operations

```python
import schedule
import time

def scheduled_tasks():
    """Run periodic tasks."""

    def morning_report():
        print("Generating morning report...")
        # Your report logic here

    def risk_check():
        print("Performing risk check...")
        # Your risk check logic here

    def end_of_day():
        print("End of day summary...")
        # Your EOD logic here

    # Schedule tasks
    schedule.every().day.at("09:00").do(morning_report)
    schedule.every().hour.do(risk_check)
    schedule.every().day.at("17:00").do(end_of_day)

    print("Scheduler started. Press Ctrl+C to stop.")

    while True:
        schedule.run_pending()
        time.sleep(60)

# Run in separate thread or process
# scheduled_tasks()
```

---

## Best Practices

1. **Always use context managers for collectors**:
   ```python
   with MT5Collector() as mt5:
       # Your code here
   ```

2. **Handle errors gracefully**:
   ```python
   try:
       result = await executor.execute(command)
   except Exception as e:
       logger.error(f"Command failed: {e}")
   ```

3. **Use async/await properly**:
   ```python
   async def main():
       # Async operations
       pass

   asyncio.run(main())
   ```

4. **Store important decisions in memory**:
   ```python
   await memory.store_decision(decision, embedding_fn)
   ```

5. **Check risk before trading**:
   ```python
   risk = await decision_engine.assess_risk(account, positions)
   if risk.overall_risk.value != "critical":
       # Proceed with trade
   ```

---

For more examples, see the `examples/` directory (coming soon) and the test files in `tests/`.
