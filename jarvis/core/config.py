"""
Configuration management for Jarvis AI system.
Centralizes all settings with validation and type safety.
"""

from pathlib import Path
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, validator


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # AI Provider Settings
    default_ai_provider: Literal["openai", "anthropic", "local"] = "openai"
    openai_api_key: str = ""
    anthropic_api_key: str = ""

    # Model Configuration
    openai_model: str = "gpt-4-turbo-preview"
    anthropic_model: str = "claude-3-opus-20240229"
    embedding_model: str = "text-embedding-3-small"

    # Database Configuration
    database_url: str = "sqlite:///./data/jarvis.db"
    vector_db_path: Path = Path("./data/vector_db")

    # MT4/MT5 Configuration
    mt5_login: str = ""
    mt5_password: str = ""
    mt5_server: str = ""
    mt5_path: str = ""

    # Google Sheets Configuration
    google_sheets_credentials_path: Path = Path("./credentials/google_sheets_credentials.json")
    google_sheets_spreadsheet_id: str = ""

    # Logging
    log_level: str = "INFO"
    log_file: Path = Path("./logs/jarvis.log")

    # Memory Configuration
    max_memory_tokens: int = 4000
    memory_retrieval_k: int = 5

    # Risk Management
    max_position_size: float = 0.02
    max_daily_loss: float = 0.05
    max_open_trades: int = 10

    # UI Configuration
    ui_theme: Literal["dark", "light"] = "dark"
    window_width: int = 1200
    window_height: int = 800

    # Feature Flags
    enable_auto_trading: bool = False
    enable_fine_tuning: bool = True
    enable_notifications: bool = True

    @validator("vector_db_path", "log_file", "google_sheets_credentials_path", pre=True)
    def ensure_path(cls, v):
        """Ensure paths are Path objects."""
        if isinstance(v, str):
            return Path(v)
        return v

    def ensure_directories(self):
        """Create necessary directories if they don't exist."""
        self.vector_db_path.parent.mkdir(parents=True, exist_ok=True)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        self.google_sheets_credentials_path.parent.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
settings.ensure_directories()
