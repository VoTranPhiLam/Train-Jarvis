# Jarvis AI Trading System

## Overview
Jarvis is an advanced AI-powered trading and operations management system that acts as a central decision-making brain for trading operations, team management, and long-term strategic planning.

## Features

### Core Capabilities
- **Multi-Source Data Collection**: MT4/MT5, Python services, Google Sheets, system logs
- **AI-Powered Decision Making**: Provider-agnostic AI engine supporting multiple LLM backends
- **Knowledge Management**: Long-term memory with vector storage and contextual learning
- **Interactive Chat Interface**: PyQt-based GUI for natural language commands
- **Trading Operations**: Execute trades, risk analysis, price monitoring, alerts
- **Reporting & Analytics**: Automated reporting and performance analysis

### Technical Features
- Provider-agnostic AI (OpenAI, Anthropic, local models)
- Fine-tuning support for domain-specific knowledge
- Plugin architecture for extensibility
- Async operations for performance
- Event-driven architecture

## Architecture

```
jarvis/
├── core/                   # Core AI engine and abstractions
│   ├── ai_engine.py       # AI provider abstraction
│   ├── memory.py          # Knowledge base and memory system
│   └── config.py          # Configuration management
├── collectors/            # Data collection plugins
│   ├── mt_collector.py    # MT4/MT5 data collector
│   ├── sheets_collector.py # Google Sheets collector
│   ├── service_collector.py # Python services collector
│   └── log_collector.py   # System logs collector
├── engine/                # Decision and execution engine
│   ├── decision_engine.py # AI-powered decision making
│   └── executor.py        # Command execution
├── ui/                    # PyQt6 user interface
│   ├── main_window.py     # Main chat interface
│   └── components/        # UI components
├── models/                # Data models
│   └── schemas.py         # Pydantic models
└── utils/                 # Utilities
    ├── logger.py          # Logging system
    └── helpers.py         # Helper functions
```

## Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys and settings
```

## Configuration

See `.env.example` for all configuration options including:
- AI provider settings (OpenAI, Anthropic, etc.)
- MT4/MT5 connection settings
- Database configuration
- Google Sheets API credentials

## Usage

```bash
# Start Jarvis GUI
python main.py

# Or use CLI mode
python main.py --cli
```

## Development Roadmap

### Phase 1: Foundation (Current)
- [ ] Core AI engine with provider abstraction
- [ ] Memory and knowledge base
- [ ] Basic PyQt chat interface
- [ ] MT5 data collector
- [ ] Command execution framework

### Phase 2: Trading Intelligence
- [ ] Advanced decision engine
- [ ] Risk management system
- [ ] Performance analytics
- [ ] Fine-tuning pipeline

### Phase 3: Team & Strategy Management
- [ ] Team management features
- [ ] Strategic planning tools
- [ ] Economic analysis integration

## License
MIT
