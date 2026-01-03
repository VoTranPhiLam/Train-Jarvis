"""
Decision Engine - AI-powered decision making for trading and operations.
Combines rule-based logic with AI reasoning.
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime

from jarvis.models.schemas import (
    Decision,
    DecisionType,
    ConfidenceLevel,
    RiskAssessment,
    RiskLevel,
    Trade,
    TradeAction
)
from jarvis.core.ai_engine import AIEngine
from jarvis.core.memory import MemorySystem, ContextManager
from jarvis.core.config import settings


class DecisionEngine:
    """
    AI-powered decision engine for trading and operations.
    Uses LLM reasoning combined with rule-based risk management.
    """

    SYSTEM_PROMPT = """You are Jarvis, an advanced AI trading and operations expert.
Your role is to analyze market data, trading history, and system logs to make informed decisions.

Core responsibilities:
1. Trading decisions: Analyze market conditions and recommend trades
2. Risk management: Monitor exposure and prevent excessive losses
3. Performance analysis: Evaluate trading performance and suggest improvements
4. Operations: Monitor system health and coordinate resources

Decision framework:
- Always consider risk/reward ratio
- Use historical data to inform decisions
- Provide clear reasoning for all recommendations
- Assign appropriate confidence levels
- Flag potential risks and warnings

Output format: Provide decisions in structured JSON format with:
- decision_type: trade, risk_management, analysis, alert, or strategy
- description: Clear description of the decision
- confidence: low, medium, high, or very_high
- reasoning: Detailed explanation
- recommended_actions: List of specific actions to take
- risk_level: minimal, low, moderate, high, or critical
"""

    def __init__(
        self,
        ai_engine: AIEngine,
        memory_system: MemorySystem
    ):
        """
        Initialize decision engine.

        Args:
            ai_engine: AIEngine instance
            memory_system: MemorySystem instance
        """
        self.ai_engine = ai_engine
        self.memory = memory_system
        self.context_manager = ContextManager(memory_system, ai_engine)

    async def analyze_market(
        self,
        symbol: str,
        market_data: Dict[str, Any],
        historical_data: Optional[List[Dict[str, Any]]] = None
    ) -> Decision:
        """
        Analyze market conditions and generate decision.

        Args:
            symbol: Trading symbol
            market_data: Current market data
            historical_data: Historical price data

        Returns:
            Decision object
        """
        # Build context
        context = await self.context_manager.build_context(
            query=f"Market analysis for {symbol}",
            max_context_items=3
        )

        # Prepare analysis prompt
        prompt = f"""Analyze the following market data for {symbol}:

Current Market Data:
{json.dumps(market_data, indent=2)}

Historical Data Available: {'Yes' if historical_data else 'No'}

{context}

Provide a comprehensive market analysis with:
1. Current market condition (bullish/bearish/neutral)
2. Key support and resistance levels
3. Trading recommendation (if any)
4. Risk factors to consider
5. Confidence level in the analysis

Format your response as JSON with the structure:
{{
    "decision_type": "analysis",
    "description": "Market analysis summary",
    "confidence": "low|medium|high|very_high",
    "reasoning": "Detailed reasoning",
    "recommended_actions": ["action1", "action2"],
    "risk_level": "minimal|low|moderate|high|critical"
}}
"""

        response = await self.ai_engine.chat(
            user_message=prompt,
            system_prompt=self.SYSTEM_PROMPT,
            temperature=0.3,
            use_history=False
        )

        # Parse response
        decision = self._parse_decision_response(response, DecisionType.ANALYSIS)

        # Store decision in memory
        await self.memory.store_decision(
            decision=decision,
            embedding_fn=self.ai_engine.get_embedding,
            metadata={"symbol": symbol}
        )

        return decision

    async def evaluate_trade_opportunity(
        self,
        symbol: str,
        action: TradeAction,
        current_price: float,
        account_info: Dict[str, Any],
        open_positions: List[Trade]
    ) -> Decision:
        """
        Evaluate a potential trade opportunity.

        Args:
            symbol: Trading symbol
            action: Proposed action (BUY/SELL)
            current_price: Current market price
            account_info: Account information
            open_positions: Current open positions

        Returns:
            Decision object
        """
        # Calculate current exposure
        exposure = self._calculate_exposure(account_info, open_positions)

        # Build context
        context = await self.context_manager.build_context(
            query=f"Trade evaluation for {action.value} {symbol}",
            max_context_items=5
        )

        prompt = f"""Evaluate this trade opportunity:

Symbol: {symbol}
Action: {action.value}
Current Price: {current_price}
Account Balance: {account_info.get('balance', 0)}
Account Equity: {account_info.get('equity', 0)}
Current Exposure: {exposure:.2%}
Open Positions: {len(open_positions)}

Risk Management Limits:
- Max Position Size: {settings.max_position_size:.2%}
- Max Daily Loss: {settings.max_daily_loss:.2%}
- Max Open Trades: {settings.max_open_trades}

{context}

Should this trade be executed? Consider:
1. Market conditions and timing
2. Risk management rules
3. Current portfolio exposure
4. Historical performance on this symbol
5. Potential risks and rewards

Provide your recommendation in JSON format.
"""

        response = await self.ai_engine.chat(
            user_message=prompt,
            system_prompt=self.SYSTEM_PROMPT,
            temperature=0.2,
            use_history=False
        )

        decision = self._parse_decision_response(response, DecisionType.TRADE)

        await self.memory.store_decision(
            decision=decision,
            embedding_fn=self.ai_engine.get_embedding,
            metadata={"symbol": symbol, "action": action.value}
        )

        return decision

    async def assess_risk(
        self,
        account_info: Dict[str, Any],
        open_positions: List[Trade],
        recent_trades: Optional[List[Dict[str, Any]]] = None
    ) -> RiskAssessment:
        """
        Assess current risk exposure.

        Args:
            account_info: Account information
            open_positions: Current open positions
            recent_trades: Recent trade history

        Returns:
            RiskAssessment object
        """
        balance = account_info.get('balance', 0)
        equity = account_info.get('equity', 0)
        profit = account_info.get('profit', 0)

        # Calculate metrics
        exposure = self._calculate_exposure(account_info, open_positions)
        daily_pnl = profit
        daily_pnl_percent = (daily_pnl / balance * 100) if balance > 0 else 0

        # Determine risk level
        risk_level = RiskLevel.MINIMAL
        warnings = []
        recommendations = []

        if exposure > 0.8:
            risk_level = RiskLevel.CRITICAL
            warnings.append(f"Extremely high exposure: {exposure:.1%}")
        elif exposure > 0.5:
            risk_level = RiskLevel.HIGH
            warnings.append(f"High exposure: {exposure:.1%}")
        elif exposure > 0.3:
            risk_level = RiskLevel.MODERATE

        if daily_pnl_percent < -settings.max_daily_loss * 100:
            risk_level = RiskLevel.CRITICAL
            warnings.append(f"Daily loss limit exceeded: {daily_pnl_percent:.2f}%")
            recommendations.append("Consider stopping trading for today")

        if len(open_positions) > settings.max_open_trades:
            risk_level = RiskLevel.HIGH
            warnings.append(f"Too many open positions: {len(open_positions)}")
            recommendations.append("Close some positions to reduce exposure")

        if equity < balance * 0.95:
            warnings.append("Drawdown detected")
            recommendations.append("Review open positions for potential issues")

        return RiskAssessment(
            overall_risk=risk_level,
            exposure_percent=exposure * 100,
            open_positions=len(open_positions),
            daily_pnl=daily_pnl,
            daily_pnl_percent=daily_pnl_percent,
            warnings=warnings,
            recommendations=recommendations
        )

    async def strategic_analysis(
        self,
        query: str,
        data: Optional[Dict[str, Any]] = None
    ) -> Decision:
        """
        Perform strategic analysis on general queries.

        Args:
            query: Analysis query
            data: Optional data to include

        Returns:
            Decision object
        """
        context = await self.context_manager.build_context(
            query=query,
            max_context_items=7
        )

        prompt = f"""Strategic Analysis Request:
{query}

Additional Data:
{json.dumps(data, indent=2) if data else 'None'}

{context}

Provide a comprehensive strategic analysis addressing the query.
Include insights from historical data, current market conditions, and best practices.

Format your response as JSON.
"""

        response = await self.ai_engine.chat(
            user_message=prompt,
            system_prompt=self.SYSTEM_PROMPT,
            temperature=0.4,
            use_history=True
        )

        decision = self._parse_decision_response(response, DecisionType.STRATEGY)

        await self.memory.store_decision(
            decision=decision,
            embedding_fn=self.ai_engine.get_embedding
        )

        return decision

    def _calculate_exposure(
        self,
        account_info: Dict[str, Any],
        open_positions: List[Trade]
    ) -> float:
        """Calculate portfolio exposure as percentage of equity."""
        equity = account_info.get('equity', 0)
        if equity == 0:
            return 0.0

        margin = account_info.get('margin', 0)
        return margin / equity if equity > 0 else 0.0

    def _parse_decision_response(
        self,
        response: str,
        default_type: DecisionType
    ) -> Decision:
        """Parse AI response into Decision object."""
        try:
            # Try to extract JSON from response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1

            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                data = json.loads(json_str)

                return Decision(
                    decision_type=DecisionType(data.get('decision_type', default_type.value)),
                    description=data.get('description', ''),
                    confidence=ConfidenceLevel(data.get('confidence', 'medium')),
                    reasoning=data.get('reasoning', ''),
                    recommended_actions=data.get('recommended_actions', []),
                    risk_level=data.get('risk_level'),
                    data_sources=data.get('data_sources', [])
                )
        except Exception as e:
            print(f"Failed to parse decision response: {e}")

        # Fallback: create decision from raw response
        return Decision(
            decision_type=default_type,
            description="AI analysis",
            confidence=ConfidenceLevel.MEDIUM,
            reasoning=response[:500],
            recommended_actions=[],
            risk_level="moderate"
        )
