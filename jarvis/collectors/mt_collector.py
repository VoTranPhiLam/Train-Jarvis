"""
MT4/MT5 Data Collector
Collects real-time and historical data from MetaTrader platforms.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import asyncio

try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    MT5_AVAILABLE = False

from jarvis.models.schemas import MarketData, Trade, TradeAction, TradeStatus
from jarvis.core.config import settings


class MT5Collector:
    """
    Collects data from MetaTrader 5 platform.
    Supports account info, positions, orders, and market data.
    """

    def __init__(self):
        """Initialize MT5 collector."""
        if not MT5_AVAILABLE:
            raise ImportError(
                "MetaTrader5 package not available. "
                "Install with: pip install MetaTrader5"
            )

        self.connected = False
        self.account_info = None

    def connect(
        self,
        login: Optional[int] = None,
        password: Optional[str] = None,
        server: Optional[str] = None,
        path: Optional[str] = None
    ) -> bool:
        """
        Connect to MT5 terminal.

        Args:
            login: MT5 account login
            password: MT5 account password
            server: MT5 server name
            path: Path to MT5 terminal

        Returns:
            Connection status
        """
        # Use settings if parameters not provided
        login = login or int(settings.mt5_login) if settings.mt5_login else None
        password = password or settings.mt5_password
        server = server or settings.mt5_server
        path = path or settings.mt5_path or None

        # Initialize MT5
        if path:
            if not mt5.initialize(path=path, login=login, password=password, server=server):
                print(f"MT5 initialization failed: {mt5.last_error()}")
                return False
        else:
            if not mt5.initialize():
                print(f"MT5 initialization failed: {mt5.last_error()}")
                return False

        # Login if credentials provided
        if login and password and server:
            if not mt5.login(login=login, password=password, server=server):
                print(f"MT5 login failed: {mt5.last_error()}")
                return False

        self.connected = True
        self.account_info = mt5.account_info()
        return True

    def disconnect(self):
        """Disconnect from MT5."""
        if self.connected:
            mt5.shutdown()
            self.connected = False

    def get_account_info(self) -> Dict[str, Any]:
        """Get account information."""
        if not self.connected:
            raise ConnectionError("Not connected to MT5")

        account = mt5.account_info()
        if account is None:
            return {}

        return {
            "balance": account.balance,
            "equity": account.equity,
            "margin": account.margin,
            "free_margin": account.margin_free,
            "margin_level": account.margin_level,
            "profit": account.profit,
            "currency": account.currency,
            "leverage": account.leverage,
            "name": account.name,
            "server": account.server,
            "login": account.login
        }

    def get_positions(self) -> List[Trade]:
        """Get all open positions."""
        if not self.connected:
            raise ConnectionError("Not connected to MT5")

        positions = mt5.positions_get()
        if positions is None:
            return []

        trades = []
        for pos in positions:
            trade = Trade(
                symbol=pos.symbol,
                action=TradeAction.BUY if pos.type == mt5.ORDER_TYPE_BUY else TradeAction.SELL,
                volume=pos.volume,
                price=pos.price_open,
                stop_loss=pos.sl if pos.sl > 0 else None,
                take_profit=pos.tp if pos.tp > 0 else None,
                status=TradeStatus.OPEN,
                ticket=pos.ticket,
                open_time=datetime.fromtimestamp(pos.time),
                profit=pos.profit,
                metadata={
                    "current_price": pos.price_current,
                    "swap": pos.swap,
                    "commission": pos.commission,
                    "magic": pos.magic,
                    "comment": pos.comment
                }
            )
            trades.append(trade)

        return trades

    def get_market_data(self, symbol: str) -> Optional[MarketData]:
        """
        Get current market data for a symbol.

        Args:
            symbol: Trading symbol

        Returns:
            MarketData object or None
        """
        if not self.connected:
            raise ConnectionError("Not connected to MT5")

        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            return None

        market_data = MarketData(
            symbol=symbol,
            bid=tick.bid,
            ask=tick.ask,
            last=tick.last,
            volume=tick.volume,
            timestamp=datetime.fromtimestamp(tick.time)
        )
        market_data.calculate_spread()

        return market_data

    def get_historical_data(
        self,
        symbol: str,
        timeframe: int = mt5.TIMEFRAME_H1 if MT5_AVAILABLE else 1,
        count: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get historical price data.

        Args:
            symbol: Trading symbol
            timeframe: MT5 timeframe constant
            count: Number of bars

        Returns:
            List of OHLCV data
        """
        if not self.connected:
            raise ConnectionError("Not connected to MT5")

        rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, count)
        if rates is None:
            return []

        data = []
        for rate in rates:
            data.append({
                "time": datetime.fromtimestamp(rate['time']),
                "open": rate['open'],
                "high": rate['high'],
                "low": rate['low'],
                "close": rate['close'],
                "volume": rate['tick_volume']
            })

        return data

    def place_order(
        self,
        symbol: str,
        action: TradeAction,
        volume: float,
        price: Optional[float] = None,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None,
        comment: str = "Jarvis AI"
    ) -> Optional[int]:
        """
        Place a trading order.

        Args:
            symbol: Trading symbol
            action: BUY or SELL
            volume: Position volume
            price: Entry price (None for market order)
            stop_loss: Stop loss price
            take_profit: Take profit price
            comment: Order comment

        Returns:
            Order ticket number or None if failed
        """
        if not self.connected:
            raise ConnectionError("Not connected to MT5")

        # Determine order type
        if action == TradeAction.BUY:
            order_type = mt5.ORDER_TYPE_BUY
        else:
            order_type = mt5.ORDER_TYPE_SELL

        # Get current price if not specified
        if price is None:
            tick = mt5.symbol_info_tick(symbol)
            price = tick.ask if action == TradeAction.BUY else tick.bid

        # Prepare request
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": volume,
            "type": order_type,
            "price": price,
            "deviation": 10,
            "magic": 234000,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        if stop_loss:
            request["sl"] = stop_loss
        if take_profit:
            request["tp"] = take_profit

        # Send order
        result = mt5.order_send(request)

        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"Order failed: {result.comment}")
            return None

        return result.order

    def close_position(self, ticket: int) -> bool:
        """
        Close a position.

        Args:
            ticket: Position ticket number

        Returns:
            Success status
        """
        if not self.connected:
            raise ConnectionError("Not connected to MT5")

        # Get position info
        position = mt5.positions_get(ticket=ticket)
        if not position:
            return False

        pos = position[0]

        # Prepare close request
        order_type = mt5.ORDER_TYPE_SELL if pos.type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY
        price = mt5.symbol_info_tick(pos.symbol).bid if pos.type == mt5.ORDER_TYPE_BUY else mt5.symbol_info_tick(pos.symbol).ask

        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": pos.symbol,
            "volume": pos.volume,
            "type": order_type,
            "position": ticket,
            "price": price,
            "deviation": 10,
            "magic": 234000,
            "comment": "Jarvis close",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        result = mt5.order_send(request)
        return result.retcode == mt5.TRADE_RETCODE_DONE

    def get_history_deals(self, days: int = 7) -> List[Dict[str, Any]]:
        """
        Get trading history.

        Args:
            days: Number of days to look back

        Returns:
            List of historical deals
        """
        if not self.connected:
            raise ConnectionError("Not connected to MT5")

        from_date = datetime.now() - timedelta(days=days)
        to_date = datetime.now()

        deals = mt5.history_deals_get(from_date, to_date)
        if deals is None:
            return []

        history = []
        for deal in deals:
            history.append({
                "ticket": deal.ticket,
                "order": deal.order,
                "time": datetime.fromtimestamp(deal.time),
                "symbol": deal.symbol,
                "type": "buy" if deal.type == mt5.ORDER_TYPE_BUY else "sell",
                "volume": deal.volume,
                "price": deal.price,
                "profit": deal.profit,
                "commission": deal.commission,
                "swap": deal.swap,
                "comment": deal.comment
            })

        return history

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()
