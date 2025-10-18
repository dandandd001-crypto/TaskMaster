"""
Database Models for Trading Signal System
"""

from sqlalchemy import Column, String, Float, DateTime, Integer, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class LastSignal(Base):
    """Tracks last signal sent per coin/timeframe to prevent duplicates"""
    __tablename__ = 'last_signals'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    coin = Column(String(20), nullable=False)
    timeframe = Column(String(10), nullable=False)
    direction = Column(String(10), nullable=False)
    confidence = Column(Float, nullable=False)
    entry_price = Column(Float)
    stop_loss = Column(Float)
    take_profit_1 = Column(Float)
    take_profit_2 = Column(Float)
    take_profit_3 = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<LastSignal {self.coin} {self.timeframe} {self.direction} @ {self.timestamp}>"


class SignalHistory(Base):
    """Complete history of all signals sent"""
    __tablename__ = 'signal_history'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    coin = Column(String(20), nullable=False)
    exchange = Column(String(20), nullable=False)
    timeframe = Column(String(10), nullable=False)
    direction = Column(String(10), nullable=False)
    confidence = Column(Float, nullable=False)
    
    entry_price = Column(Float)
    entry_zone_low = Column(Float)
    entry_zone_high = Column(Float)
    
    stop_loss = Column(Float)
    stop_loss_reason = Column(String(100))
    risk_percentage = Column(Float)
    
    take_profit_1 = Column(Float)
    take_profit_2 = Column(Float)
    take_profit_3 = Column(Float)
    risk_reward_ratio = Column(Float)
    
    confirmations = Column(Text)
    
    supertrend_bullish = Column(Boolean)
    order_block_detected = Column(Boolean)
    market_structure_bos = Column(Boolean)
    liquidity_sweep = Column(Boolean)
    fvg_present = Column(Boolean)
    fib_level = Column(Float)
    volume_above_average = Column(Boolean)
    
    timestamp = Column(DateTime, default=datetime.utcnow)
    telegram_sent = Column(Boolean, default=False)
    
    def __repr__(self):
        return f"<SignalHistory {self.coin} {self.direction} {self.confidence}/10 @ {self.timestamp}>"


class ScanLog(Base):
    """Log of scanning operations"""
    __tablename__ = 'scan_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    scan_start = Column(DateTime, default=datetime.utcnow)
    scan_end = Column(DateTime)
    tokens_scanned = Column(Integer)
    signals_generated = Column(Integer)
    errors_encountered = Column(Integer)
    status = Column(String(20))
    error_message = Column(Text)
    
    def __repr__(self):
        return f"<ScanLog {self.scan_start} - {self.tokens_scanned} tokens>"
