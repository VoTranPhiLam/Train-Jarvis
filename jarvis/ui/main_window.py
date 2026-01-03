"""
Jarvis Main Window - PyQt6 Chat Interface
Modern, dark-themed chat interface for interacting with Jarvis AI.
"""

import sys
import asyncio
from typing import Optional
from datetime import datetime

from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTextEdit,
    QLineEdit,
    QPushButton,
    QLabel,
    QStatusBar,
    QSplitter,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QTextCursor, QPalette, QColor

from jarvis.core.config import settings


class ChatWorker(QThread):
    """Worker thread for async AI chat operations."""

    response_ready = pyqtSignal(str)
    error_occurred = pyqtSignal(str)

    def __init__(self, jarvis_system, message: str):
        super().__init__()
        self.jarvis_system = jarvis_system
        self.message = message

    def run(self):
        """Execute chat in background thread."""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            response = loop.run_until_complete(
                self.jarvis_system.process_message(self.message)
            )
            loop.close()
            self.response_ready.emit(response)
        except Exception as e:
            self.error_occurred.emit(str(e))


class JarvisMainWindow(QMainWindow):
    """
    Main application window for Jarvis AI system.
    Features a modern chat interface with real-time updates.
    """

    def __init__(self, jarvis_system=None):
        super().__init__()
        self.jarvis_system = jarvis_system
        self.chat_worker = None
        self.init_ui()
        self.apply_theme()

    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Jarvis AI Trading System")
        self.setGeometry(100, 100, settings.window_width, settings.window_height)

        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QHBoxLayout(central_widget)

        # Create splitter for resizable panels
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left panel - Chat interface
        chat_panel = self.create_chat_panel()
        splitter.addWidget(chat_panel)

        # Right panel - Info tabs
        info_panel = self.create_info_panel()
        splitter.addWidget(info_panel)

        # Set splitter sizes (70% chat, 30% info)
        splitter.setSizes([700, 300])

        main_layout.addWidget(splitter)

        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.update_status("Ready")

        # Update timer for real-time data
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_info_panel)
        self.update_timer.start(5000)  # Update every 5 seconds

    def create_chat_panel(self) -> QWidget:
        """Create the chat interface panel."""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # Header
        header = QLabel("💬 Chat with Jarvis")
        header.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        layout.addWidget(header)

        # Chat display
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setFont(QFont("Consolas", 10))
        layout.addWidget(self.chat_display)

        # Input area
        input_layout = QHBoxLayout()

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Type your message here...")
        self.input_field.setFont(QFont("Arial", 11))
        self.input_field.returnPressed.connect(self.send_message)
        input_layout.addWidget(self.input_field)

        self.send_button = QPushButton("Send")
        self.send_button.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.send_button.clicked.connect(self.send_message)
        self.send_button.setMinimumWidth(80)
        input_layout.addWidget(self.send_button)

        layout.addLayout(input_layout)

        # Quick action buttons
        actions_layout = QHBoxLayout()

        quick_actions = [
            ("📊 Risk Check", "Check current risk exposure"),
            ("💰 Account Info", "Show account information"),
            ("📈 Market Analysis", "Analyze market conditions"),
            ("📋 Generate Report", "Generate performance report")
        ]

        for text, command in quick_actions:
            btn = QPushButton(text)
            btn.setToolTip(command)
            btn.clicked.connect(lambda checked, cmd=command: self.quick_action(cmd))
            actions_layout.addWidget(btn)

        layout.addLayout(actions_layout)

        return panel

    def create_info_panel(self) -> QWidget:
        """Create the information panel with tabs."""
        panel = QTabWidget()

        # Account Info Tab
        account_widget = QWidget()
        account_layout = QVBoxLayout(account_widget)
        self.account_info_label = QLabel("Account Information\n\nConnecting...")
        self.account_info_label.setFont(QFont("Consolas", 9))
        self.account_info_label.setWordWrap(True)
        account_layout.addWidget(self.account_info_label)
        account_layout.addStretch()
        panel.addTab(account_widget, "📊 Account")

        # Positions Tab
        positions_widget = QWidget()
        positions_layout = QVBoxLayout(positions_widget)
        self.positions_table = QTableWidget()
        self.positions_table.setColumnCount(5)
        self.positions_table.setHorizontalHeaderLabels(["Symbol", "Type", "Volume", "Price", "Profit"])
        positions_layout.addWidget(self.positions_table)
        panel.addTab(positions_widget, "💼 Positions")

        # Risk Tab
        risk_widget = QWidget()
        risk_layout = QVBoxLayout(risk_widget)
        self.risk_info_label = QLabel("Risk Assessment\n\nCalculating...")
        self.risk_info_label.setFont(QFont("Consolas", 9))
        self.risk_info_label.setWordWrap(True)
        risk_layout.addWidget(self.risk_info_label)
        risk_layout.addStretch()
        panel.addTab(risk_widget, "⚠️ Risk")

        # System Tab
        system_widget = QWidget()
        system_layout = QVBoxLayout(system_widget)
        self.system_info_label = QLabel(f"Jarvis AI System\n\nVersion: 0.1.0\nAI Provider: {settings.default_ai_provider}\nStatus: Active")
        self.system_info_label.setFont(QFont("Consolas", 9))
        self.system_info_label.setWordWrap(True)
        system_layout.addWidget(self.system_info_label)
        system_layout.addStretch()
        panel.addTab(system_widget, "⚙️ System")

        return panel

    def apply_theme(self):
        """Apply dark or light theme based on settings."""
        if settings.ui_theme == "dark":
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #1e1e1e;
                }
                QWidget {
                    background-color: #1e1e1e;
                    color: #d4d4d4;
                }
                QTextEdit {
                    background-color: #252526;
                    color: #d4d4d4;
                    border: 1px solid #3e3e42;
                    border-radius: 4px;
                    padding: 8px;
                }
                QLineEdit {
                    background-color: #3c3c3c;
                    color: #d4d4d4;
                    border: 1px solid #3e3e42;
                    border-radius: 4px;
                    padding: 8px;
                }
                QPushButton {
                    background-color: #0e639c;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    padding: 8px 16px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #1177bb;
                }
                QPushButton:pressed {
                    background-color: #0d5689;
                }
                QLabel {
                    color: #d4d4d4;
                }
                QTabWidget::pane {
                    border: 1px solid #3e3e42;
                    background-color: #252526;
                }
                QTabBar::tab {
                    background-color: #2d2d30;
                    color: #d4d4d4;
                    padding: 8px 16px;
                    border: 1px solid #3e3e42;
                }
                QTabBar::tab:selected {
                    background-color: #0e639c;
                }
                QTableWidget {
                    background-color: #252526;
                    color: #d4d4d4;
                    gridline-color: #3e3e42;
                    border: 1px solid #3e3e42;
                }
                QHeaderView::section {
                    background-color: #2d2d30;
                    color: #d4d4d4;
                    padding: 4px;
                    border: 1px solid #3e3e42;
                }
                QStatusBar {
                    background-color: #007acc;
                    color: white;
                }
            """)
        else:
            # Light theme
            self.setStyleSheet("")

    def append_message(self, role: str, message: str):
        """Append a message to the chat display."""
        timestamp = datetime.now().strftime("%H:%M:%S")

        if role == "user":
            formatted = f'<div style="margin: 10px 0;"><b style="color: #4ec9b0;">[{timestamp}] You:</b> {message}</div>'
        elif role == "assistant":
            formatted = f'<div style="margin: 10px 0;"><b style="color: #569cd6;">[{timestamp}] Jarvis:</b> {message}</div>'
        elif role == "system":
            formatted = f'<div style="margin: 10px 0;"><i style="color: #6a9955;">[{timestamp}] System: {message}</i></div>'
        else:
            formatted = f'<div style="margin: 10px 0;">{message}</div>'

        self.chat_display.append(formatted)
        self.chat_display.moveCursor(QTextCursor.MoveOperation.End)

    def send_message(self):
        """Send user message to Jarvis."""
        message = self.input_field.text().strip()
        if not message:
            return

        # Clear input
        self.input_field.clear()

        # Display user message
        self.append_message("user", message)

        # Disable input while processing
        self.input_field.setEnabled(False)
        self.send_button.setEnabled(False)
        self.update_status("Processing...")

        if self.jarvis_system:
            # Process with Jarvis system
            self.chat_worker = ChatWorker(self.jarvis_system, message)
            self.chat_worker.response_ready.connect(self.on_response_ready)
            self.chat_worker.error_occurred.connect(self.on_error)
            self.chat_worker.start()
        else:
            # Demo mode
            self.on_response_ready(f"Echo: {message} (Demo mode - Jarvis system not initialized)")

    def on_response_ready(self, response: str):
        """Handle AI response."""
        self.append_message("assistant", response)
        self.input_field.setEnabled(True)
        self.send_button.setEnabled(True)
        self.input_field.setFocus()
        self.update_status("Ready")

    def on_error(self, error: str):
        """Handle error."""
        self.append_message("system", f"Error: {error}")
        self.input_field.setEnabled(True)
        self.send_button.setEnabled(True)
        self.input_field.setFocus()
        self.update_status("Error occurred")

    def quick_action(self, command: str):
        """Execute quick action."""
        self.input_field.setText(command)
        self.send_message()

    def update_info_panel(self):
        """Update information panel with real-time data."""
        if not self.jarvis_system:
            return

        try:
            # Update account info
            if hasattr(self.jarvis_system, 'mt5') and self.jarvis_system.mt5:
                account = self.jarvis_system.mt5.get_account_info()
                account_text = f"""Account Information

Balance: ${account.get('balance', 0):.2f}
Equity: ${account.get('equity', 0):.2f}
Margin: ${account.get('margin', 0):.2f}
Free Margin: ${account.get('free_margin', 0):.2f}
Profit: ${account.get('profit', 0):.2f}
Leverage: 1:{account.get('leverage', 0)}
"""
                self.account_info_label.setText(account_text)

                # Update positions table
                positions = self.jarvis_system.mt5.get_positions()
                self.positions_table.setRowCount(len(positions))
                for i, pos in enumerate(positions):
                    self.positions_table.setItem(i, 0, QTableWidgetItem(pos.symbol))
                    self.positions_table.setItem(i, 1, QTableWidgetItem(pos.action.value))
                    self.positions_table.setItem(i, 2, QTableWidgetItem(str(pos.volume)))
                    self.positions_table.setItem(i, 3, QTableWidgetItem(f"{pos.price:.5f}"))
                    self.positions_table.setItem(i, 4, QTableWidgetItem(f"${pos.profit:.2f}"))

        except Exception as e:
            print(f"Error updating info panel: {e}")

    def update_status(self, message: str):
        """Update status bar."""
        self.status_bar.showMessage(message)

    def closeEvent(self, event):
        """Handle window close event."""
        self.update_timer.stop()
        if self.chat_worker and self.chat_worker.isRunning():
            self.chat_worker.quit()
            self.chat_worker.wait()
        event.accept()


def main():
    """Run Jarvis UI in standalone mode."""
    app = QApplication(sys.argv)
    window = JarvisMainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
