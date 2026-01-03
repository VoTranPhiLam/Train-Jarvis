"""
Pydantic models for data validation and serialization.
Defines core data structures used throughout Jarvis.
"""

from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class MessageRole(str, Enum):
    """Chat message roles."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class Message(BaseModel):
    """Chat message model."""
    role: MessageRole
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class TradeAction(str, Enum):
    """Trading action types."""
    BUY = "buy"
    SELL = "sell"
    CLOSE = "close"
    MODIFY = "modify"


class TradeStatus(str, Enum):
    """Trade status types."""
    PENDING = "pending"
    OPEN = "open"
    CLOSED = "closed"
    CANCELLED = "cancelled"


class Trade(BaseModel):
    """Trading position model."""
    symbol: str
    action: TradeAction
    volume: float
    price: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    status: TradeStatus = TradeStatus.PENDING
    ticket: Optional[int] = None
    open_time: Optional[datetime] = None
    close_time: Optional[datetime] = None
    profit: Optional[float] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class DecisionType(str, Enum):
    """Decision types."""
    TRADE = "trade"
    RISK_MANAGEMENT = "risk_management"
    ANALYSIS = "analysis"
    ALERT = "alert"
    STRATEGY = "strategy"


class ConfidenceLevel(str, Enum):
    """Confidence levels for decisions."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


class Decision(BaseModel):
    """AI decision model."""
    decision_type: DecisionType
    description: str
    confidence: ConfidenceLevel
    reasoning: str
    data_sources: List[str] = Field(default_factory=list)
    recommended_actions: List[str] = Field(default_factory=list)
    risk_level: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class MarketData(BaseModel):
    """Market data snapshot."""
    symbol: str
    bid: float
    ask: float
    last: float
    volume: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    spread: Optional[float] = None
    change: Optional[float] = None
    change_percent: Optional[float] = None

    def calculate_spread(self):
        """Calculate bid-ask spread."""
        self.spread = self.ask - self.bid
        return self.spread


class RiskLevel(str, Enum):
    """Risk level classifications."""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class RiskAssessment(BaseModel):
    """Risk assessment model."""
    overall_risk: RiskLevel
    exposure_percent: float
    open_positions: int
    daily_pnl: float
    daily_pnl_percent: float
    warnings: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class CommandType(str, Enum):
    """Command types that Jarvis can execute."""
    OPEN_TRADE = "open_trade"
    CLOSE_TRADE = "close_trade"
    GET_PRICE = "get_price"
    RISK_CHECK = "risk_check"
    GENERATE_REPORT = "generate_report"
    ANALYZE_MARKET = "analyze_market"
    SET_ALERT = "set_alert"
    QUERY_DATA = "query_data"


class Command(BaseModel):
    """Command execution model."""
    command_type: CommandType
    parameters: Dict[str, Any] = Field(default_factory=dict)
    user_message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class CommandStatus(str, Enum):
    """Command execution status."""
    SUCCESS = "success"
    FAILED = "failed"
    PARTIAL = "partial"


class CommandResult(BaseModel):
    """Command execution result."""
    command: Command
    status: CommandStatus
    result: Any = None
    error: Optional[str] = None
    execution_time: float = 0.0
    timestamp: datetime = Field(default_factory=datetime.utcnow)
