"""
System Log Collector
Collects and analyzes system logs for insights and monitoring.
"""

import re
from typing import List, Dict, Any, Optional, Callable
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict
import json


class LogEntry:
    """Represents a single log entry."""

    def __init__(
        self,
        timestamp: datetime,
        level: str,
        message: str,
        source: str = "",
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.timestamp = timestamp
        self.level = level
        self.message = message
        self.source = source
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "timestamp": self.timestamp.isoformat(),
            "level": self.level,
            "message": self.message,
            "source": self.source,
            "metadata": self.metadata
        }


class LogCollector:
    """
    Collects and analyzes system logs.
    Supports multiple log formats and sources.
    """

    # Common log level patterns
    LEVEL_PATTERNS = {
        "ERROR": r"(ERROR|ERR|CRITICAL|FATAL)",
        "WARNING": r"(WARNING|WARN)",
        "INFO": r"(INFO|INFORMATION)",
        "DEBUG": r"(DEBUG|TRACE)"
    }

    def __init__(self, log_directory: Optional[Path] = None):
        """
        Initialize log collector.

        Args:
            log_directory: Directory containing log files
        """
        self.log_directory = log_directory or Path("./logs")
        self.log_directory.mkdir(parents=True, exist_ok=True)
        self.parsers: List[Callable] = []
        self._register_default_parsers()

    def _register_default_parsers(self):
        """Register default log parsers."""
        self.parsers = [
            self._parse_standard_log,
            self._parse_json_log,
            self._parse_python_log
        ]

    def _parse_standard_log(self, line: str) -> Optional[LogEntry]:
        """
        Parse standard log format: [timestamp] LEVEL: message

        Example: [2024-01-01 12:00:00] ERROR: Something went wrong
        """
        pattern = r'\[([^\]]+)\]\s+(\w+):\s+(.+)'
        match = re.match(pattern, line)

        if match:
            try:
                timestamp_str, level, message = match.groups()
                timestamp = datetime.fromisoformat(timestamp_str.replace(' ', 'T'))
                return LogEntry(timestamp, level, message)
            except Exception:
                return None
        return None

    def _parse_json_log(self, line: str) -> Optional[LogEntry]:
        """Parse JSON formatted logs."""
        try:
            data = json.loads(line)
            timestamp = datetime.fromisoformat(data.get('timestamp', datetime.now().isoformat()))
            level = data.get('level', 'INFO')
            message = data.get('message', '')
            source = data.get('source', '')
            metadata = {k: v for k, v in data.items() if k not in ['timestamp', 'level', 'message', 'source']}

            return LogEntry(timestamp, level, message, source, metadata)
        except Exception:
            return None

    def _parse_python_log(self, line: str) -> Optional[LogEntry]:
        """
        Parse Python logging format.

        Example: 2024-01-01 12:00:00,123 - module - ERROR - message
        """
        pattern = r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}(?:,\d{3})?)\s+-\s+(\w+)\s+-\s+(\w+)\s+-\s+(.+)'
        match = re.match(pattern, line)

        if match:
            try:
                timestamp_str, source, level, message = match.groups()
                timestamp = datetime.strptime(timestamp_str.split(',')[0], '%Y-%m-%d %H:%M:%S')
                return LogEntry(timestamp, level, message, source)
            except Exception:
                return None
        return None

    def parse_log_line(self, line: str) -> Optional[LogEntry]:
        """
        Parse a log line using registered parsers.

        Args:
            line: Log line to parse

        Returns:
            LogEntry or None if parsing failed
        """
        for parser in self.parsers:
            entry = parser(line)
            if entry:
                return entry
        return None

    def read_log_file(
        self,
        file_path: Path,
        max_lines: Optional[int] = None
    ) -> List[LogEntry]:
        """
        Read and parse a log file.

        Args:
            file_path: Path to log file
            max_lines: Maximum lines to read

        Returns:
            List of LogEntry objects
        """
        entries = []

        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                for i, line in enumerate(f):
                    if max_lines and i >= max_lines:
                        break

                    line = line.strip()
                    if not line:
                        continue

                    entry = self.parse_log_line(line)
                    if entry:
                        entries.append(entry)
        except Exception as e:
            print(f"Error reading log file {file_path}: {e}")

        return entries

    def collect_logs(
        self,
        pattern: str = "*.log",
        since: Optional[datetime] = None,
        max_files: Optional[int] = None
    ) -> List[LogEntry]:
        """
        Collect logs from directory.

        Args:
            pattern: File pattern to match
            since: Only include logs after this time
            max_files: Maximum number of files to process

        Returns:
            List of LogEntry objects
        """
        log_files = sorted(
            self.log_directory.glob(pattern),
            key=lambda p: p.stat().st_mtime,
            reverse=True
        )

        if max_files:
            log_files = log_files[:max_files]

        all_entries = []
        for log_file in log_files:
            entries = self.read_log_file(log_file)

            # Filter by time if specified
            if since:
                entries = [e for e in entries if e.timestamp >= since]

            all_entries.extend(entries)

        # Sort by timestamp
        all_entries.sort(key=lambda e: e.timestamp, reverse=True)
        return all_entries

    def analyze_logs(
        self,
        entries: List[LogEntry],
        group_by: str = "level"
    ) -> Dict[str, Any]:
        """
        Analyze log entries.

        Args:
            entries: List of log entries
            group_by: Field to group by (level, source, etc.)

        Returns:
            Analysis results
        """
        analysis = {
            "total_entries": len(entries),
            "by_level": defaultdict(int),
            "by_source": defaultdict(int),
            "timeline": [],
            "error_messages": [],
            "warning_messages": []
        }

        for entry in entries:
            # Count by level
            analysis["by_level"][entry.level] += 1

            # Count by source
            if entry.source:
                analysis["by_source"][entry.source] += 1

            # Collect errors and warnings
            if entry.level in ["ERROR", "CRITICAL", "FATAL"]:
                analysis["error_messages"].append({
                    "timestamp": entry.timestamp.isoformat(),
                    "message": entry.message,
                    "source": entry.source
                })
            elif entry.level in ["WARNING", "WARN"]:
                analysis["warning_messages"].append({
                    "timestamp": entry.timestamp.isoformat(),
                    "message": entry.message,
                    "source": entry.source
                })

        # Convert defaultdicts to regular dicts
        analysis["by_level"] = dict(analysis["by_level"])
        analysis["by_source"] = dict(analysis["by_source"])

        return analysis

    def get_recent_errors(
        self,
        hours: int = 24,
        max_errors: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Get recent error logs.

        Args:
            hours: Number of hours to look back
            max_errors: Maximum number of errors to return

        Returns:
            List of error log dictionaries
        """
        since = datetime.now() - timedelta(hours=hours)
        entries = self.collect_logs(since=since)

        errors = [
            entry.to_dict()
            for entry in entries
            if entry.level in ["ERROR", "CRITICAL", "FATAL"]
        ]

        return errors[:max_errors]

    def search_logs(
        self,
        query: str,
        case_sensitive: bool = False,
        max_results: int = 100
    ) -> List[LogEntry]:
        """
        Search logs for a pattern.

        Args:
            query: Search query (supports regex)
            case_sensitive: Case sensitive search
            max_results: Maximum results to return

        Returns:
            Matching log entries
        """
        flags = 0 if case_sensitive else re.IGNORECASE
        pattern = re.compile(query, flags)

        entries = self.collect_logs()
        matches = [
            entry for entry in entries
            if pattern.search(entry.message)
        ]

        return matches[:max_results]

    def export_analysis(
        self,
        output_file: Path,
        hours: int = 24
    ):
        """
        Export log analysis to file.

        Args:
            output_file: Output file path
            hours: Number of hours to analyze
        """
        since = datetime.now() - timedelta(hours=hours)
        entries = self.collect_logs(since=since)
        analysis = self.analyze_logs(entries)

        with open(output_file, 'w') as f:
            json.dump(analysis, f, indent=2, default=str)
