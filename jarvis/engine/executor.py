"""
Command Executor - Executes real-world commands and operations.
Translates AI decisions and user commands into actual system actions.
"""

import time
from typing import Any, Optional, Dict, List
from datetime import datetime

from jarvis.models.schemas import (
    Command,
    CommandResult,
    CommandStatus,
    CommandType,
    Trade,
    TradeAction,
    MarketData
)
from jarvis.collectors.mt_collector import MT5Collector
from jarvis.collectors.sheets_collector import GoogleSheetsCollector
from jarvis.engine.decision_engine import DecisionEngine
from jarvis.core.config import settings


class CommandExecutor:
    """
    Executes commands from users and AI decisions.
    Provides the interface between decisions and real-world actions.
    """

    def __init__(
        self,
        mt5_collector: Optional[MT5Collector] = None,
        sheets_collector: Optional[GoogleSheetsCollector] = None,
        decision_engine: Optional[DecisionEngine] = None
    ):
        """
        Initialize command executor.

        Args:
            mt5_collector: MT5Collector instance
            sheets_collector: GoogleSheetsCollector instance
            decision_engine: DecisionEngine instance
        """
        self.mt5 = mt5_collector
        self.sheets = sheets_collector
        self.decision_engine = decision_engine
        self.command_history: List[CommandResult] = []

    async def execute(self, command: Command) -> CommandResult:
        """
        Execute a command.

        Args:
            command: Command to execute

        Returns:
            CommandResult with execution outcome
        """
        start_time = time.time()
        result = None
        error = None
        status = CommandStatus.SUCCESS

        try:
            if command.command_type == CommandType.OPEN_TRADE:
                result = await self._execute_open_trade(command.parameters)

            elif command.command_type == CommandType.CLOSE_TRADE:
                result = await self._execute_close_trade(command.parameters)

            elif command.command_type == CommandType.GET_PRICE:
                result = await self._execute_get_price(command.parameters)

            elif command.command_type == CommandType.RISK_CHECK:
                result = await self._execute_risk_check(command.parameters)

            elif command.command_type == CommandType.GENERATE_REPORT:
                result = await self._execute_generate_report(command.parameters)

            elif command.command_type == CommandType.ANALYZE_MARKET:
                result = await self._execute_analyze_market(command.parameters)

            elif command.command_type == CommandType.SET_ALERT:
                result = await self._execute_set_alert(command.parameters)

            elif command.command_type == CommandType.QUERY_DATA:
                result = await self._execute_query_data(command.parameters)

            else:
                raise ValueError(f"Unknown command type: {command.command_type}")

        except Exception as e:
            error = str(e)
            status = CommandStatus.FAILED
            result = None

        execution_time = time.time() - start_time

        command_result = CommandResult(
            command=command,
            status=status,
            result=result,
            error=error,
            execution_time=execution_time
        )

        self.command_history.append(command_result)
        return command_result

    async def _execute_open_trade(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute open trade command."""
        if not self.mt5:
            raise RuntimeError("MT5 collector not available")

        symbol = params.get('symbol')
        action = TradeAction(params.get('action', 'buy'))
        volume = float(params.get('volume', 0.01))
        stop_loss = params.get('stop_loss')
        take_profit = params.get('take_profit')

        # Check if auto-trading is enabled
        if not settings.enable_auto_trading:
            return {
                "status": "blocked",
                "message": "Auto-trading is disabled. Enable in settings to execute trades.",
                "recommendation": f"Would open {action.value} {volume} {symbol}"
            }

        # Get AI decision if decision engine available
        if self.decision_engine:
            account_info = self.mt5.get_account_info()
            positions = self.mt5.get_positions()
            market_data = self.mt5.get_market_data(symbol)

            decision = await self.decision_engine.evaluate_trade_opportunity(
                symbol=symbol,
                action=action,
                current_price=market_data.bid if action == TradeAction.SELL else market_data.ask,
                account_info=account_info,
                open_positions=positions
            )

            # Check if AI recommends this trade
            if decision.confidence.value in ['low'] or decision.risk_level in ['high', 'critical']:
                return {
                    "status": "rejected",
                    "message": "AI decision engine rejected this trade",
                    "reasoning": decision.reasoning,
                    "confidence": decision.confidence.value,
                    "risk_level": decision.risk_level
                }

        # Execute trade
        ticket = self.mt5.place_order(
            symbol=symbol,
            action=action,
            volume=volume,
            stop_loss=stop_loss,
            take_profit=take_profit
        )

        if ticket:
            # Log to Google Sheets if available
            if self.sheets:
                market_data = self.mt5.get_market_data(symbol)
                self.sheets.log_trade(
                    symbol=symbol,
                    action=action.value,
                    volume=volume,
                    price=market_data.bid if action == TradeAction.SELL else market_data.ask
                )

            return {
                "status": "success",
                "ticket": ticket,
                "symbol": symbol,
                "action": action.value,
                "volume": volume,
                "message": f"Trade opened successfully: {action.value} {volume} {symbol}"
            }
        else:
            raise RuntimeError("Failed to place order")

    async def _execute_close_trade(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute close trade command."""
        if not self.mt5:
            raise RuntimeError("MT5 collector not available")

        ticket = params.get('ticket')
        if not ticket:
            # Close all positions if no ticket specified
            positions = self.mt5.get_positions()
            closed = []

            for pos in positions:
                if self.mt5.close_position(pos.ticket):
                    closed.append(pos.ticket)

            return {
                "status": "success",
                "closed_positions": len(closed),
                "tickets": closed,
                "message": f"Closed {len(closed)} positions"
            }
        else:
            # Close specific position
            success = self.mt5.close_position(int(ticket))

            if success:
                return {
                    "status": "success",
                    "ticket": ticket,
                    "message": f"Position {ticket} closed successfully"
                }
            else:
                raise RuntimeError(f"Failed to close position {ticket}")

    async def _execute_get_price(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute get price command."""
        if not self.mt5:
            raise RuntimeError("MT5 collector not available")

        symbol = params.get('symbol')
        market_data = self.mt5.get_market_data(symbol)

        if market_data:
            return {
                "symbol": symbol,
                "bid": market_data.bid,
                "ask": market_data.ask,
                "spread": market_data.spread,
                "timestamp": market_data.timestamp.isoformat()
            }
        else:
            raise RuntimeError(f"Failed to get price for {symbol}")

    async def _execute_risk_check(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute risk check command."""
        if not self.mt5:
            raise RuntimeError("MT5 collector not available")

        if not self.decision_engine:
            raise RuntimeError("Decision engine not available")

        account_info = self.mt5.get_account_info()
        positions = self.mt5.get_positions()
        history = self.mt5.get_history_deals(days=1)

        risk_assessment = await self.decision_engine.assess_risk(
            account_info=account_info,
            open_positions=positions,
            recent_trades=history
        )

        return {
            "risk_level": risk_assessment.overall_risk.value,
            "exposure_percent": round(risk_assessment.exposure_percent, 2),
            "open_positions": risk_assessment.open_positions,
            "daily_pnl": round(risk_assessment.daily_pnl, 2),
            "daily_pnl_percent": round(risk_assessment.daily_pnl_percent, 2),
            "warnings": risk_assessment.warnings,
            "recommendations": risk_assessment.recommendations
        }

    async def _execute_generate_report(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute generate report command."""
        if not self.mt5:
            raise RuntimeError("MT5 collector not available")

        report_type = params.get('type', 'summary')
        days = params.get('days', 7)

        account_info = self.mt5.get_account_info()
        positions = self.mt5.get_positions()
        history = self.mt5.get_history_deals(days=days)

        # Calculate statistics
        total_trades = len(history)
        profitable_trades = sum(1 for h in history if h.get('profit', 0) > 0)
        win_rate = (profitable_trades / total_trades * 100) if total_trades > 0 else 0
        total_profit = sum(h.get('profit', 0) for h in history)

        report = {
            "report_type": report_type,
            "period_days": days,
            "generated_at": datetime.now().isoformat(),
            "account": {
                "balance": account_info.get('balance'),
                "equity": account_info.get('equity'),
                "profit": account_info.get('profit'),
                "margin": account_info.get('margin'),
                "free_margin": account_info.get('free_margin')
            },
            "statistics": {
                "total_trades": total_trades,
                "profitable_trades": profitable_trades,
                "losing_trades": total_trades - profitable_trades,
                "win_rate": round(win_rate, 2),
                "total_profit": round(total_profit, 2)
            },
            "open_positions": len(positions),
            "position_details": [
                {
                    "symbol": p.symbol,
                    "action": p.action.value,
                    "volume": p.volume,
                    "profit": p.profit
                }
                for p in positions
            ]
        }

        # Save to Google Sheets if available
        if self.sheets:
            self.sheets.update_performance_metrics(
                metrics=report['statistics'],
                worksheet_name="PerformanceReports"
            )

        return report

    async def _execute_analyze_market(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute market analysis command."""
        if not self.mt5:
            raise RuntimeError("MT5 collector not available")

        if not self.decision_engine:
            raise RuntimeError("Decision engine not available")

        symbol = params.get('symbol')
        market_data = self.mt5.get_market_data(symbol)
        historical_data = self.mt5.get_historical_data(symbol, count=100)

        decision = await self.decision_engine.analyze_market(
            symbol=symbol,
            market_data={
                "bid": market_data.bid,
                "ask": market_data.ask,
                "spread": market_data.spread
            },
            historical_data=historical_data
        )

        return {
            "symbol": symbol,
            "analysis": decision.description,
            "reasoning": decision.reasoning,
            "confidence": decision.confidence.value,
            "recommended_actions": decision.recommended_actions,
            "risk_level": decision.risk_level,
            "current_price": {
                "bid": market_data.bid,
                "ask": market_data.ask
            }
        }

    async def _execute_set_alert(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute set alert command."""
        symbol = params.get('symbol')
        condition = params.get('condition')  # e.g., "price > 1.1000"
        message = params.get('message', f"Alert triggered for {symbol}")

        # TODO: Implement alert system
        return {
            "status": "created",
            "symbol": symbol,
            "condition": condition,
            "message": "Alert system coming soon"
        }

    async def _execute_query_data(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute data query command."""
        source = params.get('source', 'mt5')
        query = params.get('query', '')

        if source == 'mt5' and self.mt5:
            # Return various MT5 data based on query
            if 'account' in query.lower():
                return self.mt5.get_account_info()
            elif 'position' in query.lower():
                positions = self.mt5.get_positions()
                return {"positions": [p.dict() for p in positions]}
            elif 'history' in query.lower():
                history = self.mt5.get_history_deals(days=7)
                return {"history": history}

        elif source == 'sheets' and self.sheets:
            worksheet = params.get('worksheet', 'Trades')
            data = self.sheets.read_as_dict(worksheet)
            return {"data": data}

        return {"message": "No data available for query"}

    def get_command_history(self, limit: int = 10) -> List[CommandResult]:
        """Get recent command history."""
        return self.command_history[-limit:]

    def clear_history(self):
        """Clear command history."""
        self.command_history = []
