# Jarvis AI Trading System - Usage Guide

## Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd Train-Jarvis

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your settings
nano .env  # or your preferred editor
```

Required configurations:
- **AI Provider API Keys**: Set either `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`
- **MT5 Credentials** (optional): Login, password, server
- **Google Sheets** (optional): Credentials file path and spreadsheet ID

### 3. Running Jarvis

**GUI Mode (Recommended):**
```bash
python main.py
```

**CLI Mode:**
```bash
python main.py --cli
```

**Specify AI Provider:**
```bash
python main.py --provider anthropic  # Use Claude
python main.py --provider openai     # Use GPT-4
```

## Features & Commands

### 💬 Natural Language Interface

Jarvis understands natural language. You can ask questions or give commands in plain English:

**Trading Operations:**
- "Check current risk exposure"
- "What's the price of EURUSD?"
- "Analyze XAUUSD market conditions"
- "Open a buy position on GBPUSD"
- "Close position ticket 12345"

**Account & Performance:**
- "Show my account balance"
- "Generate performance report"
- "What's my current P&L?"
- "How many positions do I have open?"

**Analysis & Strategy:**
- "What are the market conditions for EURUSD?"
- "Should I trade now?"
- "Analyze my trading history"
- "What's my win rate?"

**Risk Management:**
- "What's my current exposure?"
- "Am I at risk?"
- "Check my daily loss"
- "What are my open positions?"

### 🎯 Direct Commands

Jarvis also recognizes specific command patterns:

| Intent | Example |
|--------|---------|
| Risk Check | "risk check", "check exposure" |
| Account Info | "account info", "balance" |
| Market Analysis | "analyze EURUSD", "market analysis" |
| Price Quote | "EURUSD price", "get price XAUUSD" |
| Generate Report | "generate report", "performance report" |

### 🎨 GUI Interface

The PyQt GUI provides:

1. **Chat Panel**: Main conversation interface with Jarvis
2. **Account Tab**: Real-time account information
3. **Positions Tab**: List of open positions
4. **Risk Tab**: Current risk assessment
5. **System Tab**: System status and information

**Quick Action Buttons:**
- 📊 Risk Check
- 💰 Account Info
- 📈 Market Analysis
- 📋 Generate Report

### 🔧 Advanced Usage

#### Custom AI Provider

Switch AI providers on the fly:

```python
from jarvis.core.ai_engine import AIEngine

ai_engine = AIEngine(provider="anthropic")
ai_engine.switch_provider("openai")
```

#### Fine-tuning Knowledge Base

Store custom knowledge:

```python
await memory.store_knowledge(
    knowledge_text="EURUSD typically has higher volatility during London session",
    category="trading_tips"
)
```

#### Execute Commands Programmatically

```python
from jarvis.models.schemas import Command, CommandType

command = Command(
    command_type=CommandType.ANALYZE_MARKET,
    parameters={"symbol": "EURUSD"}
)

result = await executor.execute(command)
```

## Configuration Options

### AI Settings

```env
DEFAULT_AI_PROVIDER=openai          # openai, anthropic, or local
OPENAI_MODEL=gpt-4-turbo-preview
ANTHROPIC_MODEL=claude-3-opus-20240229
```

### Risk Management

```env
MAX_POSITION_SIZE=0.02    # 2% max per trade
MAX_DAILY_LOSS=0.05       # 5% max daily drawdown
MAX_OPEN_TRADES=10        # Maximum concurrent positions
```

### Features

```env
ENABLE_AUTO_TRADING=false     # Safety: disabled by default
ENABLE_FINE_TUNING=true
ENABLE_NOTIFICATIONS=true
```

### Memory Settings

```env
MAX_MEMORY_TOKENS=4000       # Context window for memory
MEMORY_RETRIEVAL_K=5         # Number of relevant memories to retrieve
```

## Data Collection

### MT5 Integration

Jarvis automatically collects:
- Account information
- Open positions
- Historical trades
- Market data (real-time and historical)

### Google Sheets Integration

Set up Google Sheets for:
- Trade logging
- Performance tracking
- Strategy parameters
- Team collaboration

**Setup Steps:**
1. Create a Google Cloud project
2. Enable Sheets API
3. Create service account credentials
4. Download JSON key to `credentials/` folder
5. Share your spreadsheet with service account email

### Log Collection

Jarvis monitors system logs for:
- Errors and warnings
- Trading activity
- System health
- Performance metrics

## Safety Features

### 🛡️ Built-in Safeguards

1. **Auto-Trading Disabled by Default**
   - Must explicitly enable in `.env`
   - AI recommendations reviewed before execution

2. **Risk Management Rules**
   - Position size limits
   - Daily loss limits
   - Maximum open trades
   - Exposure monitoring

3. **AI Decision Validation**
   - Confidence level checking
   - Risk assessment
   - Historical context
   - Multi-factor analysis

### ⚠️ Best Practices

1. **Start with Demo Account**: Test Jarvis on demo before live trading
2. **Conservative Settings**: Use small position sizes initially
3. **Monitor Regularly**: Review AI decisions and performance
4. **Keep Logs**: Jarvis logs all activities for audit
5. **Gradual Automation**: Start manual, gradually trust AI recommendations

## Troubleshooting

### Common Issues

**MT5 Connection Failed:**
- Check MT5 is running
- Verify credentials in `.env`
- Ensure terminal allows automated trading

**AI Provider Error:**
- Verify API key is correct
- Check internet connection
- Ensure API credits available

**Google Sheets Error:**
- Verify credentials file exists
- Check spreadsheet is shared with service account
- Ensure Sheets API is enabled

**Memory Issues:**
- Clear old memories: Delete `data/vector_db/`
- Reduce `MAX_MEMORY_TOKENS`
- Limit conversation history

### Debug Mode

Enable detailed logging:

```env
LOG_LEVEL=DEBUG
```

View logs:
```bash
tail -f logs/jarvis.log
```

## Examples

### Example 1: Morning Trading Routine

```
You: Good morning Jarvis, what's my account status?
Jarvis: [Shows account balance, equity, open positions]

You: Any overnight movements on my positions?
Jarvis: [Analyzes open positions and P&L changes]

You: Check current risk exposure
Jarvis: [Performs risk assessment, shows warnings if any]

You: Analyze EURUSD market conditions
Jarvis: [Provides market analysis with AI insights]
```

### Example 2: End of Day Review

```
You: Generate performance report for last 7 days
Jarvis: [Shows detailed performance statistics]

You: What was my best performing trade?
Jarvis: [Analyzes history and highlights top trades]

You: Any patterns in my losing trades?
Jarvis: [AI analysis of losing patterns]

You: Save these insights to Google Sheets
Jarvis: [Logs to spreadsheet for review]
```

### Example 3: Strategy Development

```
You: What's the typical daily range for XAUUSD?
Jarvis: [Analyzes historical data]

You: Remember that XAUUSD is most volatile during US session
Jarvis: [Stores in knowledge base]

You: When should I trade gold?
Jarvis: [Retrieves knowledge and provides recommendation]
```

## Next Steps

1. **Customize System Prompts**: Edit decision engine prompts for your strategy
2. **Add Custom Collectors**: Extend data collection to other sources
3. **Fine-tune AI**: Train on your trading history
4. **Build Custom UI**: Extend PyQt interface with your widgets
5. **Integrate Webhooks**: Add alert notifications (Telegram, Discord, etc.)

## Support

For issues, questions, or feature requests:
- Check logs in `logs/jarvis.log`
- Review memory stats: Jarvis tracks all interactions
- Consult API documentation for your AI provider
- Review MT5 terminal logs for trading errors

Remember: Jarvis is a tool to assist your trading, not replace your judgment. Always review AI recommendations before execution!
