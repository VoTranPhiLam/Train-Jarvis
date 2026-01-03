# Jarvis System Architecture

## Overview

Jarvis is a modular, scalable AI-powered trading and operations management system built with a provider-agnostic architecture that allows seamless switching between different AI backends.

## System Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        Jarvis AI System                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              User Interface Layer                        │  │
│  │                                                           │  │
│  │  ┌────────────────┐        ┌──────────────────┐         │  │
│  │  │  PyQt6 GUI     │        │   CLI Interface  │         │  │
│  │  │  - Chat Window │        │   - Interactive  │         │  │
│  │  │  - Dashboards  │        │   - Scriptable   │         │  │
│  │  └────────────────┘        └──────────────────┘         │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           │                                     │
│  ┌────────────────────────▼─────────────────────────────────┐  │
│  │              Core AI Engine Layer                        │  │
│  │                                                           │  │
│  │  ┌──────────────────────────────────────────────────┐   │  │
│  │  │         AI Provider Abstraction                  │   │  │
│  │  │  ┌─────────┐  ┌──────────┐  ┌────────────┐     │   │  │
│  │  │  │ OpenAI  │  │ Anthropic│  │ Local LLM  │     │   │  │
│  │  │  │  GPT-4  │  │  Claude  │  │ Llama/GGUF │     │   │  │
│  │  │  └─────────┘  └──────────┘  └────────────┘     │   │  │
│  │  └──────────────────────────────────────────────────┘   │  │
│  │                                                           │  │
│  │  ┌──────────────────────────────────────────────────┐   │  │
│  │  │         Memory & Knowledge System                │   │  │
│  │  │  - Vector DB (ChromaDB)                          │   │  │
│  │  │  - Conversation History                          │   │  │
│  │  │  - Trade History                                 │   │  │
│  │  │  - Decision Log                                  │   │  │
│  │  │  - Custom Knowledge Base                         │   │  │
│  │  └──────────────────────────────────────────────────┘   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           │                                     │
│  ┌────────────────────────▼─────────────────────────────────┐  │
│  │           Decision & Execution Engine                    │  │
│  │                                                           │  │
│  │  ┌──────────────────────────────────────────────────┐   │  │
│  │  │         Decision Engine                          │   │  │
│  │  │  - Market Analysis                               │   │  │
│  │  │  - Trade Evaluation                              │   │  │
│  │  │  - Risk Assessment                               │   │  │
│  │  │  - Strategic Planning                            │   │  │
│  │  └──────────────────────────────────────────────────┘   │  │
│  │                                                           │  │
│  │  ┌──────────────────────────────────────────────────┐   │  │
│  │  │         Command Executor                         │   │  │
│  │  │  - Open/Close Trades                             │   │  │
│  │  │  - Price Queries                                 │   │  │
│  │  │  - Report Generation                             │   │  │
│  │  │  - Alert Management                              │   │  │
│  │  └──────────────────────────────────────────────────┘   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           │                                     │
│  ┌────────────────────────▼─────────────────────────────────┐  │
│  │            Data Collection Layer                         │  │
│  │                                                           │  │
│  │  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐   │  │
│  │  │MT5 Collector│  │Google Sheets │  │Log Collector │   │  │
│  │  │- Positions  │  │- Performance │  │- System Logs │   │  │
│  │  │- History    │  │- Strategies  │  │- Errors      │   │  │
│  │  │- Market Data│  │- Team Data   │  │- Analytics   │   │  │
│  │  └─────────────┘  └──────────────┘  └──────────────┘   │  │
│  │                                                           │  │
│  │  ┌─────────────────────────────────────────────────┐    │  │
│  │  │     Plugin System (Future Extensibility)        │    │  │
│  │  │  - Custom Data Sources                          │    │  │
│  │  │  - External APIs                                │    │  │
│  │  │  - Webhook Integrations                         │    │  │
│  │  └─────────────────────────────────────────────────┘    │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. AI Engine (`jarvis/core/ai_engine.py`)

**Purpose**: Provider-agnostic AI abstraction layer

**Key Features**:
- Abstract base class for AI providers
- Support for OpenAI, Anthropic, and local models
- Streaming and non-streaming chat
- Embedding generation
- Conversation history management

**Design Pattern**: Strategy Pattern + Factory Pattern

```python
class AIEngine:
    def __init__(self, provider: str)
    async def chat(messages, temperature, max_tokens)
    async def stream_chat(messages)
    async def get_embedding(text)
    def switch_provider(provider)
```

### 2. Memory System (`jarvis/core/memory.py`)

**Purpose**: Long-term knowledge and context management

**Components**:
- **Vector Database**: ChromaDB for semantic search
- **Collections**:
  - Conversations
  - Trades
  - Decisions
  - Knowledge

**Key Features**:
- Semantic search across all data
- Context retrieval for AI prompts
- Historical learning
- Custom knowledge storage

**Design Pattern**: Repository Pattern

### 3. Decision Engine (`jarvis/engine/decision_engine.py`)

**Purpose**: AI-powered decision making

**Capabilities**:
- Market analysis
- Trade opportunity evaluation
- Risk assessment
- Strategic planning

**Decision Types**:
- `TRADE`: Trading decisions
- `RISK_MANAGEMENT`: Risk assessments
- `ANALYSIS`: Market analysis
- `ALERT`: Warnings and alerts
- `STRATEGY`: Strategic planning

**AI Integration**:
- Combines LLM reasoning with rule-based logic
- Uses memory system for context
- Confidence scoring
- Risk level assessment

### 4. Command Executor (`jarvis/engine/executor.py`)

**Purpose**: Execute real-world actions

**Supported Commands**:
- `OPEN_TRADE`: Place trading orders
- `CLOSE_TRADE`: Close positions
- `GET_PRICE`: Query market prices
- `RISK_CHECK`: Assess current risk
- `GENERATE_REPORT`: Create reports
- `ANALYZE_MARKET`: Market analysis
- `SET_ALERT`: Configure alerts
- `QUERY_DATA`: Data retrieval

**Safety Features**:
- Auto-trading flag (disabled by default)
- AI validation before execution
- Risk management checks
- Command history tracking

### 5. Data Collectors

#### MT5 Collector (`jarvis/collectors/mt_collector.py`)

**Purpose**: MetaTrader 5 integration

**Capabilities**:
- Account information
- Position management
- Market data (real-time & historical)
- Order execution
- Trade history

#### Google Sheets Collector (`jarvis/collectors/sheets_collector.py`)

**Purpose**: Google Sheets integration

**Capabilities**:
- Trade logging
- Performance tracking
- Strategy parameter storage
- Team collaboration data

#### Log Collector (`jarvis/collectors/log_collector.py`)

**Purpose**: System log analysis

**Capabilities**:
- Multi-format log parsing
- Error detection
- Pattern analysis
- Performance monitoring

### 6. User Interface

#### PyQt6 GUI (`jarvis/ui/main_window.py`)

**Features**:
- Modern dark theme
- Real-time chat interface
- Multiple information tabs
- Quick action buttons
- Status updates

**Tabs**:
- Account: Balance, equity, margin
- Positions: Open trades
- Risk: Risk assessment
- System: Status and info

#### CLI Interface (`main.py --cli`)

**Features**:
- Interactive command line
- Same functionality as GUI
- Scriptable
- Headless operation

## Data Flow

### 1. User Message Processing

```
User Input
    ↓
Parse Intent
    ↓
Command? ─→ Yes ─→ Execute Command ─→ Format Result
    │                                      ↓
    No                                 Display
    ↓
AI Chat
    ↓
Retrieve Context from Memory
    ↓
Generate Response
    ↓
Store in Memory
    ↓
Display
```

### 2. Trading Decision Flow

```
Market Data + User Request
    ↓
Decision Engine
    ↓
Retrieve Historical Context
    ↓
AI Analysis
    ↓
Risk Assessment
    ↓
Decision Object
    ↓
Auto-Trading Enabled? ─→ No ─→ Show Recommendation
    │
    Yes
    ↓
Execute Trade
    ↓
Log to Memory + Sheets
    ↓
Update UI
```

### 3. Memory Retrieval Flow

```
User Query
    ↓
Generate Embedding
    ↓
Search All Collections
    ↓
Rank by Relevance
    ↓
Retrieve Top K Results
    ↓
Format Context
    ↓
Include in AI Prompt
```

## Design Principles

### 1. Modularity
- Each component is independent
- Clear interfaces between layers
- Easy to test and maintain

### 2. Extensibility
- Plugin architecture for collectors
- Provider abstraction for AI
- Command pattern for operations

### 3. Safety First
- Auto-trading disabled by default
- Multiple risk checks
- Audit trail (logging + memory)
- AI validation before execution

### 4. Provider Agnostic
- No vendor lock-in
- Easy to switch AI providers
- Support for local models

### 5. Async by Default
- Non-blocking operations
- Concurrent data collection
- Responsive UI

## Technology Stack

### Core
- **Python 3.10+**: Main language
- **asyncio**: Async operations
- **Pydantic**: Data validation
- **python-dotenv**: Configuration

### AI & ML
- **OpenAI**: GPT-4 integration
- **Anthropic**: Claude integration
- **ChromaDB**: Vector database
- **sentence-transformers**: Embeddings

### UI
- **PyQt6**: Desktop GUI
- **Qt WebEngine**: Rich content

### Trading
- **MetaTrader5**: MT5 Python API

### Data
- **SQLAlchemy**: ORM
- **pandas**: Data processing
- **gspread**: Google Sheets API

### Utilities
- **loguru**: Advanced logging
- **requests/aiohttp**: HTTP clients

## Scalability Considerations

### Current Scale
- Single user
- Local execution
- Embedded database

### Future Scale

**Multi-User Support**:
- PostgreSQL for shared data
- Redis for caching
- User authentication

**Distributed Processing**:
- Celery for task queue
- RabbitMQ for messaging
- Separate decision workers

**Cloud Deployment**:
- Docker containerization
- Kubernetes orchestration
- Cloud vector DB (Pinecone)

## Security

### Current Measures
- API keys in environment variables
- No hardcoded credentials
- Credential files in .gitignore

### Future Enhancements
- Encrypted credential storage
- Role-based access control
- Audit logging
- Session management

## Extension Points

### 1. New Data Collectors
Implement `BaseCollector` interface:
```python
class CustomCollector:
    def connect(self) -> bool
    def collect_data(self) -> Dict[str, Any]
    def disconnect(self)
```

### 2. New AI Providers
Implement `BaseAIProvider`:
```python
class CustomProvider(BaseAIProvider):
    async def chat(self, messages)
    async def stream_chat(self, messages)
    async def get_embedding(self, text)
```

### 3. New Command Types
Add to `CommandType` enum and implement in executor:
```python
class CommandType(Enum):
    CUSTOM_COMMAND = "custom_command"

# In executor:
async def _execute_custom_command(self, params)
```

### 4. Custom UI Components
Extend PyQt windows:
```python
class CustomTab(QWidget):
    # Your custom UI logic
```

## Performance Optimization

### Current Optimizations
- Async operations
- Streaming responses
- Cached embeddings
- Batch operations

### Future Optimizations
- Connection pooling
- Query result caching
- Lazy loading
- Background data collection

## Testing Strategy

### Unit Tests
- Test individual components
- Mock external dependencies
- Fast execution

### Integration Tests
- Test component interactions
- Use test database
- Verify data flow

### E2E Tests
- Test complete workflows
- Use demo trading account
- Validate UI interactions

## Monitoring & Observability

### Logging
- Structured logging with loguru
- Multiple log levels
- File rotation
- Centralized logs

### Metrics (Future)
- Trading performance
- AI response times
- Error rates
- System health

### Alerts (Future)
- Critical errors
- Risk threshold breaches
- System failures
- Performance degradation
