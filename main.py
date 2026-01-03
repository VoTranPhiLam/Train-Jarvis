"""
Jarvis AI Trading System - Main Entry Point
Integrates all components and provides unified interface.
"""

import sys
import asyncio
import argparse
from pathlib import Path

from loguru import logger

from jarvis.core.config import settings
from jarvis.core.ai_engine import AIEngine
from jarvis.core.memory import MemorySystem
from jarvis.collectors.mt_collector import MT5Collector
from jarvis.collectors.sheets_collector import GoogleSheetsCollector
from jarvis.collectors.log_collector import LogCollector
from jarvis.engine.decision_engine import DecisionEngine
from jarvis.engine.executor import CommandExecutor
from jarvis.ui.main_window import JarvisMainWindow
from jarvis.utils.logger import setup_logger
from jarvis.models.schemas import (
    Command,
    CommandType,
    MessageRole,
    Message
)


class JarvisSystem:
    """
    Main Jarvis AI System integrating all components.
    Provides unified interface for AI-powered trading operations.
    """

    def __init__(self, headless: bool = False):
        """
        Initialize Jarvis system.

        Args:
            headless: Run without GUI (CLI mode)
        """
        self.headless = headless

        # Setup logging
        setup_logger()
        logger.info("Initializing Jarvis AI Trading System...")

        # Initialize core components
        logger.info("Initializing AI Engine...")
        self.ai_engine = AIEngine(provider=settings.default_ai_provider)

        logger.info("Initializing Memory System...")
        self.memory = MemorySystem()

        logger.info("Initializing Decision Engine...")
        self.decision_engine = DecisionEngine(
            ai_engine=self.ai_engine,
            memory_system=self.memory
        )

        # Initialize data collectors
        self.mt5 = None
        self.sheets = None
        self.log_collector = LogCollector()

        # Initialize command executor
        self.executor = CommandExecutor(
            mt5_collector=self.mt5,
            sheets_collector=self.sheets,
            decision_engine=self.decision_engine
        )

        logger.info("Jarvis system initialized successfully")

    def connect_mt5(self) -> bool:
        """
        Connect to MT5 platform.

        Returns:
            Connection status
        """
        try:
            logger.info("Connecting to MT5...")
            self.mt5 = MT5Collector()
            success = self.mt5.connect()

            if success:
                self.executor.mt5 = self.mt5
                logger.info("MT5 connected successfully")
                return True
            else:
                logger.warning("MT5 connection failed")
                return False
        except Exception as e:
            logger.error(f"MT5 connection error: {e}")
            return False

    def connect_google_sheets(self) -> bool:
        """
        Connect to Google Sheets.

        Returns:
            Connection status
        """
        try:
            logger.info("Connecting to Google Sheets...")
            self.sheets = GoogleSheetsCollector()
            success = self.sheets.connect()

            if success:
                self.executor.sheets = self.sheets
                logger.info("Google Sheets connected successfully")
                return True
            else:
                logger.warning("Google Sheets connection failed")
                return False
        except Exception as e:
            logger.error(f"Google Sheets connection error: {e}")
            return False

    async def process_message(self, user_message: str) -> str:
        """
        Process user message and generate response.

        Args:
            user_message: User's input message

        Returns:
            AI response
        """
        logger.info(f"Processing message: {user_message}")

        # Parse intent and extract command
        command_result = await self._parse_and_execute_command(user_message)

        if command_result:
            # Command was executed
            response = self._format_command_result(command_result)
        else:
            # General conversation
            system_prompt = """You are Jarvis, an AI trading assistant.
You help users with:
- Trading operations (open/close trades, check prices)
- Risk management (assess risk, check exposure)
- Market analysis (analyze symbols, generate reports)
- System operations (query data, set alerts)

Be helpful, concise, and professional. Always prioritize risk management."""

            response = await self.ai_engine.chat(
                user_message=user_message,
                system_prompt=system_prompt,
                temperature=0.7,
                use_history=True
            )

        # Store conversation in memory
        await self.memory.store_conversation(
            messages=[
                Message(role=MessageRole.USER, content=user_message),
                Message(role=MessageRole.ASSISTANT, content=response)
            ],
            embedding_fn=self.ai_engine.get_embedding
        )

        return response

    async def _parse_and_execute_command(self, user_message: str):
        """Parse user message for commands and execute if found."""
        message_lower = user_message.lower()

        # Command patterns
        if any(word in message_lower for word in ['risk', 'exposure', 'check risk']):
            command = Command(
                command_type=CommandType.RISK_CHECK,
                user_message=user_message
            )
            return await self.executor.execute(command)

        elif any(word in message_lower for word in ['account', 'balance', 'equity']):
            command = Command(
                command_type=CommandType.QUERY_DATA,
                parameters={"source": "mt5", "query": "account"},
                user_message=user_message
            )
            return await self.executor.execute(command)

        elif 'report' in message_lower or 'performance' in message_lower:
            command = Command(
                command_type=CommandType.GENERATE_REPORT,
                parameters={"type": "summary", "days": 7},
                user_message=user_message
            )
            return await self.executor.execute(command)

        elif 'analyze' in message_lower and any(word in message_lower for word in ['market', 'symbol']):
            # Extract symbol (simple pattern matching)
            words = user_message.split()
            symbol = "EURUSD"  # Default
            for i, word in enumerate(words):
                if word.upper() in ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'BTCUSD']:
                    symbol = word.upper()
                    break

            command = Command(
                command_type=CommandType.ANALYZE_MARKET,
                parameters={"symbol": symbol},
                user_message=user_message
            )
            return await self.executor.execute(command)

        elif 'price' in message_lower:
            words = user_message.split()
            symbol = "EURUSD"
            for word in words:
                if word.upper() in ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD']:
                    symbol = word.upper()
                    break

            command = Command(
                command_type=CommandType.GET_PRICE,
                parameters={"symbol": symbol},
                user_message=user_message
            )
            return await self.executor.execute(command)

        return None

    def _format_command_result(self, result) -> str:
        """Format command result for display."""
        if result.status.value == "success":
            if result.command.command_type == CommandType.RISK_CHECK:
                data = result.result
                response = f"""**Risk Assessment**

- Risk Level: {data['risk_level'].upper()}
- Exposure: {data['exposure_percent']:.2f}%
- Open Positions: {data['open_positions']}
- Daily P&L: ${data['daily_pnl']:.2f} ({data['daily_pnl_percent']:.2f}%)

"""
                if data['warnings']:
                    response += "⚠️ **Warnings:**\n" + "\n".join(f"- {w}" for w in data['warnings']) + "\n"

                if data['recommendations']:
                    response += "\n💡 **Recommendations:**\n" + "\n".join(f"- {r}" for r in data['recommendations'])

                return response

            elif result.command.command_type == CommandType.GENERATE_REPORT:
                data = result.result
                return f"""**Performance Report** ({data['period_days']} days)

**Account:**
- Balance: ${data['account']['balance']:.2f}
- Equity: ${data['account']['equity']:.2f}
- Profit: ${data['account']['profit']:.2f}

**Statistics:**
- Total Trades: {data['statistics']['total_trades']}
- Win Rate: {data['statistics']['win_rate']:.2f}%
- Total Profit: ${data['statistics']['total_profit']:.2f}

**Open Positions:** {data['open_positions']}
"""

            elif result.command.command_type == CommandType.ANALYZE_MARKET:
                data = result.result
                return f"""**Market Analysis: {data['symbol']}**

{data['analysis']}

**Reasoning:** {data['reasoning']}

**Confidence:** {data['confidence']}
**Risk Level:** {data['risk_level']}

**Current Price:**
- Bid: {data['current_price']['bid']:.5f}
- Ask: {data['current_price']['ask']:.5f}

**Recommended Actions:**
{chr(10).join(f'- {action}' for action in data['recommended_actions'])}
"""

            elif result.command.command_type == CommandType.GET_PRICE:
                data = result.result
                return f"""**{data['symbol']} Price**

- Bid: {data['bid']:.5f}
- Ask: {data['ask']:.5f}
- Spread: {data['spread']:.5f}
"""

            else:
                return f"Command executed successfully: {result.result}"

        else:
            return f"Error: {result.error}"

    async def interactive_cli(self):
        """Run interactive CLI mode."""
        logger.info("Starting Jarvis CLI mode")
        print("\n" + "="*60)
        print("  JARVIS AI Trading System - Interactive CLI")
        print("="*60)
        print(f"  AI Provider: {settings.default_ai_provider}")
        print(f"  Type 'exit' or 'quit' to exit")
        print("="*60 + "\n")

        while True:
            try:
                user_input = input("You: ").strip()

                if user_input.lower() in ['exit', 'quit', 'q']:
                    print("\nShutting down Jarvis... Goodbye!")
                    break

                if not user_input:
                    continue

                response = await self.process_message(user_input)
                print(f"\nJarvis: {response}\n")

            except KeyboardInterrupt:
                print("\n\nInterrupted. Shutting down...")
                break
            except Exception as e:
                logger.error(f"Error in CLI: {e}")
                print(f"\nError: {e}\n")

    def run_gui(self):
        """Run GUI mode."""
        from PyQt6.QtWidgets import QApplication

        logger.info("Starting Jarvis GUI mode")
        app = QApplication(sys.argv)
        window = JarvisMainWindow(jarvis_system=self)
        window.show()
        sys.exit(app.exec())

    def run(self):
        """Start Jarvis system."""
        # Connect to services
        self.connect_mt5()
        self.connect_google_sheets()

        if self.headless:
            asyncio.run(self.interactive_cli())
        else:
            self.run_gui()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Jarvis AI Trading System")
    parser.add_argument(
        '--cli',
        action='store_true',
        help='Run in CLI mode (no GUI)'
    )
    parser.add_argument(
        '--provider',
        type=str,
        choices=['openai', 'anthropic', 'local'],
        help='AI provider to use'
    )

    args = parser.parse_args()

    # Override provider if specified
    if args.provider:
        settings.default_ai_provider = args.provider

    # Initialize and run Jarvis
    jarvis = JarvisSystem(headless=args.cli)
    jarvis.run()


if __name__ == "__main__":
    main()
