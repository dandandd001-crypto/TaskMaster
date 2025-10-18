"""
Configuration Settings for Trading Signal System
"""

import os
from typing import List
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """Application settings loaded from environment variables"""
    
    def __init__(self):
        self.MEXC_API_KEY = os.getenv('MEXC_API_KEY', '')
        self.MEXC_API_SECRET = os.getenv('MEXC_API_SECRET', '')
        
        active = os.getenv('ACTIVE_EXCHANGES', 'mexc')
        self.ACTIVE_EXCHANGES = [e.strip().lower() for e in active.split(',')]
        
        self.TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
        self.TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '')
        self.TELEGRAM_MONITOR_BOT_TOKEN = os.getenv('TELEGRAM_MONITOR_BOT_TOKEN', '')
        self.TELEGRAM_MONITOR_CHAT_ID = os.getenv('TELEGRAM_MONITOR_CHAT_ID', '')
        
        self.DB_HOST = os.getenv('DB_HOST', 'localhost')
        self.DB_PORT = int(os.getenv('DB_PORT', '5432'))
        self.DB_NAME = os.getenv('DB_NAME', 'trading_pro')
        self.DB_USER = os.getenv('DB_USER', 'trader')
        self.DB_PASSWORD = os.getenv('DB_PASSWORD', '')
        
        self.SCAN_INTERVAL = int(os.getenv('SCAN_INTERVAL', '60'))
        self.BATCH_SIZE = int(os.getenv('BATCH_SIZE', '50'))
        self.BATCH_INTERVAL = int(os.getenv('BATCH_INTERVAL', '5'))
        
        trend_tf = os.getenv('TREND_TIMEFRAMES', '1h,4h')
        self.TREND_TIMEFRAMES = [tf.strip() for tf in trend_tf.split(',')]
        self.ENTRY_TIMEFRAME = os.getenv('ENTRY_TIMEFRAME', '15m')
        self.ALL_TIMEFRAMES = list(set(self.TREND_TIMEFRAMES + [self.ENTRY_TIMEFRAME]))
        
        self.MIN_CONFIDENCE = float(os.getenv('MIN_CONFIDENCE', '7'))
        self.MIN_RISK_REWARD = float(os.getenv('MIN_RISK_REWARD', '2.0'))
        self.SIGNAL_MODE = os.getenv('SIGNAL_MODE', 'trend_change')
        
        self.MIN_DAILY_VOLUME_USD = float(os.getenv('MIN_DAILY_VOLUME_USD', '5000000'))
        
        self.TP1_PERCENTAGE = int(os.getenv('TP1_PERCENTAGE', '25'))
        self.TP2_PERCENTAGE = int(os.getenv('TP2_PERCENTAGE', '50'))
        self.TP3_PERCENTAGE = int(os.getenv('TP3_PERCENTAGE', '25'))
        self.ATR_MULTIPLIER = float(os.getenv('ATR_MULTIPLIER', '2.0'))
        
        self.WEIGHT_SUPERTREND = int(os.getenv('WEIGHT_SUPERTREND', '2'))
        self.WEIGHT_ORDER_BLOCK = int(os.getenv('WEIGHT_ORDER_BLOCK', '3'))
        self.WEIGHT_MARKET_STRUCTURE = int(os.getenv('WEIGHT_MARKET_STRUCTURE', '2'))
        self.WEIGHT_LIQUIDITY_SWEEP = int(os.getenv('WEIGHT_LIQUIDITY_SWEEP', '2'))
        self.WEIGHT_FVG = int(os.getenv('WEIGHT_FVG', '1'))
        self.WEIGHT_VOLUME = int(os.getenv('WEIGHT_VOLUME', '1'))
        self.WEIGHT_FIB = int(os.getenv('WEIGHT_FIB', '2'))
        
        self.ENABLE_BACKTESTING = self._get_bool('ENABLE_BACKTESTING', False)
        self.BACKTEST_DAYS = int(os.getenv('BACKTEST_DAYS', '30'))
        self.LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    def _get_bool(self, key: str, default: bool = False) -> bool:
        """Convert environment variable to boolean"""
        value = os.getenv(key, str(default)).lower()
        return value in ('true', '1', 'yes', 'on')
    
    def get_max_score(self) -> int:
        """Calculate maximum possible confidence score"""
        return (self.WEIGHT_SUPERTREND + self.WEIGHT_ORDER_BLOCK + 
                self.WEIGHT_MARKET_STRUCTURE + self.WEIGHT_LIQUIDITY_SWEEP + 
                self.WEIGHT_FVG + self.WEIGHT_VOLUME + self.WEIGHT_FIB)
    
    def get_database_url(self) -> str:
        """Get PostgreSQL database URL"""
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    def get_async_database_url(self) -> str:
        """Get async PostgreSQL database URL"""
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

settings = Settings()
