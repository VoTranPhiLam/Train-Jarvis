"""
Google Sheets Data Collector
Collects and syncs data with Google Sheets.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
import json

try:
    import gspread
    from google.oauth2.service_account import Credentials
    GSPREAD_AVAILABLE = True
except ImportError:
    GSPREAD_AVAILABLE = False

from jarvis.core.config import settings


class GoogleSheetsCollector:
    """
    Collects data from Google Sheets and writes updates.
    Useful for tracking strategies, performance, and team data.
    """

    SCOPES = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive'
    ]

    def __init__(
        self,
        credentials_path: Optional[str] = None,
        spreadsheet_id: Optional[str] = None
    ):
        """
        Initialize Google Sheets collector.

        Args:
            credentials_path: Path to service account credentials JSON
            spreadsheet_id: Google Sheets spreadsheet ID
        """
        if not GSPREAD_AVAILABLE:
            raise ImportError(
                "gspread not available. Install with: "
                "pip install gspread google-auth"
            )

        self.credentials_path = credentials_path or settings.google_sheets_credentials_path
        self.spreadsheet_id = spreadsheet_id or settings.google_sheets_spreadsheet_id
        self.client = None
        self.spreadsheet = None

    def connect(self) -> bool:
        """
        Connect to Google Sheets API.

        Returns:
            Connection status
        """
        try:
            creds = Credentials.from_service_account_file(
                str(self.credentials_path),
                scopes=self.SCOPES
            )
            self.client = gspread.authorize(creds)

            if self.spreadsheet_id:
                self.spreadsheet = self.client.open_by_key(self.spreadsheet_id)

            return True
        except Exception as e:
            print(f"Failed to connect to Google Sheets: {e}")
            return False

    def get_worksheet(self, name: str):
        """Get worksheet by name."""
        if not self.spreadsheet:
            raise ConnectionError("Not connected to spreadsheet")

        try:
            return self.spreadsheet.worksheet(name)
        except gspread.exceptions.WorksheetNotFound:
            # Create if doesn't exist
            return self.spreadsheet.add_worksheet(title=name, rows=100, cols=20)

    def read_data(
        self,
        worksheet_name: str,
        range_notation: Optional[str] = None
    ) -> List[List[Any]]:
        """
        Read data from worksheet.

        Args:
            worksheet_name: Name of the worksheet
            range_notation: Range in A1 notation (e.g., 'A1:D10')

        Returns:
            List of rows
        """
        worksheet = self.get_worksheet(worksheet_name)

        if range_notation:
            return worksheet.get(range_notation)
        else:
            return worksheet.get_all_values()

    def read_as_dict(
        self,
        worksheet_name: str,
        key_column: int = 0
    ) -> List[Dict[str, Any]]:
        """
        Read data as list of dictionaries.

        Args:
            worksheet_name: Name of the worksheet
            key_column: Column index for headers (default: 0)

        Returns:
            List of dictionaries
        """
        worksheet = self.get_worksheet(worksheet_name)
        return worksheet.get_all_records()

    def write_data(
        self,
        worksheet_name: str,
        data: List[List[Any]],
        start_cell: str = 'A1'
    ) -> bool:
        """
        Write data to worksheet.

        Args:
            worksheet_name: Name of the worksheet
            data: 2D list of data
            start_cell: Starting cell in A1 notation

        Returns:
            Success status
        """
        try:
            worksheet = self.get_worksheet(worksheet_name)
            worksheet.update(start_cell, data)
            return True
        except Exception as e:
            print(f"Failed to write data: {e}")
            return False

    def append_row(
        self,
        worksheet_name: str,
        row_data: List[Any]
    ) -> bool:
        """
        Append a row to worksheet.

        Args:
            worksheet_name: Name of the worksheet
            row_data: List of cell values

        Returns:
            Success status
        """
        try:
            worksheet = self.get_worksheet(worksheet_name)
            worksheet.append_row(row_data)
            return True
        except Exception as e:
            print(f"Failed to append row: {e}")
            return False

    def log_trade(
        self,
        symbol: str,
        action: str,
        volume: float,
        price: float,
        profit: Optional[float] = None,
        worksheet_name: str = "Trades"
    ) -> bool:
        """
        Log a trade to Google Sheets.

        Args:
            symbol: Trading symbol
            action: Trade action (buy/sell)
            volume: Position volume
            price: Entry price
            profit: Profit/loss
            worksheet_name: Worksheet name

        Returns:
            Success status
        """
        row = [
            datetime.now().isoformat(),
            symbol,
            action,
            volume,
            price,
            profit or ""
        ]
        return self.append_row(worksheet_name, row)

    def log_decision(
        self,
        decision_type: str,
        description: str,
        confidence: str,
        worksheet_name: str = "Decisions"
    ) -> bool:
        """
        Log an AI decision to Google Sheets.

        Args:
            decision_type: Type of decision
            description: Decision description
            confidence: Confidence level
            worksheet_name: Worksheet name

        Returns:
            Success status
        """
        row = [
            datetime.now().isoformat(),
            decision_type,
            description,
            confidence
        ]
        return self.append_row(worksheet_name, row)

    def get_strategy_parameters(
        self,
        worksheet_name: str = "Strategy"
    ) -> Dict[str, Any]:
        """
        Read strategy parameters from Google Sheets.

        Args:
            worksheet_name: Worksheet name

        Returns:
            Dictionary of strategy parameters
        """
        data = self.read_as_dict(worksheet_name)
        if not data:
            return {}

        # Convert list of dicts to single dict
        params = {}
        for row in data:
            if 'parameter' in row and 'value' in row:
                params[row['parameter']] = row['value']

        return params

    def update_performance_metrics(
        self,
        metrics: Dict[str, Any],
        worksheet_name: str = "Performance"
    ) -> bool:
        """
        Update performance metrics in Google Sheets.

        Args:
            metrics: Dictionary of metrics
            worksheet_name: Worksheet name

        Returns:
            Success status
        """
        row = [datetime.now().isoformat()]
        row.extend(list(metrics.values()))

        return self.append_row(worksheet_name, row)

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        # gspread doesn't need explicit disconnect
        pass
