"""
Database Manager for Trading Signal System
"""

import asyncio
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, Session
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Optional, List
import logging

from database.models import Base, LastSignal, SignalHistory, ScanLog
from config import settings

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self):
        self.sync_engine = None
        self.async_engine = None
        self.async_session_maker = None
        self.sync_session_maker = None
    
    def initialize_sync(self):
        """Initialize synchronous database connection"""
        try:
            db_url = settings.get_database_url()
            self.sync_engine = create_engine(db_url, pool_pre_ping=True, pool_recycle=300)
            self.sync_session_maker = sessionmaker(bind=self.sync_engine)
            logger.info("Sync database engine initialized")
        except Exception as e:
            logger.error(f"Failed to initialize sync database: {e}")
            raise
    
    def initialize_async(self):
        """Initialize asynchronous database connection"""
        try:
            db_url = settings.get_async_database_url()
            self.async_engine = create_async_engine(db_url, pool_pre_ping=True, pool_recycle=300)
            self.async_session_maker = sessionmaker(
                self.async_engine, class_=AsyncSession, expire_on_commit=False
            )
            logger.info("Async database engine initialized")
        except Exception as e:
            logger.error(f"Failed to initialize async database: {e}")
            raise
    
    async def create_tables(self):
        """Create all database tables"""
        try:
            async with self.async_engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Failed to create tables: {e}")
            raise
    
    @asynccontextmanager
    async def get_session(self):
        """Get async database session"""
        async with self.async_session_maker() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
    
    async def get_last_signal(self, coin: str, timeframe: str) -> Optional[LastSignal]:
        """Get last signal for coin/timeframe combination"""
        try:
            async with self.get_session() as session:
                result = await session.execute(
                    f"SELECT * FROM last_signals WHERE coin = '{coin}' AND timeframe = '{timeframe}' ORDER BY timestamp DESC LIMIT 1"
                )
                return result.fetchone()
        except Exception as e:
            logger.error(f"Failed to get last signal: {e}")
            return None
    
    async def save_signal(self, signal_data: dict):
        """Save new signal to database"""
        try:
            async with self.get_session() as session:
                last_signal = LastSignal(
                    coin=signal_data['coin'],
                    timeframe=signal_data['timeframe'],
                    direction=signal_data['direction'],
                    confidence=signal_data['confidence'],
                    entry_price=signal_data.get('entry_price'),
                    stop_loss=signal_data.get('stop_loss'),
                    take_profit_1=signal_data.get('tp1'),
                    take_profit_2=signal_data.get('tp2'),
                    take_profit_3=signal_data.get('tp3'),
                    timestamp=datetime.utcnow()
                )
                
                signal_history = SignalHistory(
                    coin=signal_data['coin'],
                    exchange=signal_data.get('exchange', 'MEXC'),
                    timeframe=signal_data['timeframe'],
                    direction=signal_data['direction'],
                    confidence=signal_data['confidence'],
                    entry_price=signal_data.get('entry_price'),
                    entry_zone_low=signal_data.get('entry_zone_low'),
                    entry_zone_high=signal_data.get('entry_zone_high'),
                    stop_loss=signal_data.get('stop_loss'),
                    stop_loss_reason=signal_data.get('sl_reason'),
                    risk_percentage=signal_data.get('risk_percentage'),
                    take_profit_1=signal_data.get('tp1'),
                    take_profit_2=signal_data.get('tp2'),
                    take_profit_3=signal_data.get('tp3'),
                    risk_reward_ratio=signal_data.get('risk_reward'),
                    confirmations=signal_data.get('confirmations'),
                    supertrend_bullish=signal_data.get('supertrend_bullish'),
                    order_block_detected=signal_data.get('order_block_detected'),
                    market_structure_bos=signal_data.get('market_structure_bos'),
                    liquidity_sweep=signal_data.get('liquidity_sweep'),
                    fvg_present=signal_data.get('fvg_present'),
                    fib_level=signal_data.get('fib_level'),
                    volume_above_average=signal_data.get('volume_above_average'),
                    telegram_sent=False
                )
                
                session.add(last_signal)
                session.add(signal_history)
                await session.commit()
                logger.info(f"Signal saved: {signal_data['coin']} {signal_data['direction']} {signal_data['timeframe']}")
        except Exception as e:
            logger.error(f"Failed to save signal: {e}")
            raise
    
    async def check_signal_allowed(self, coin: str, timeframe: str, direction: str) -> bool:
        """Check if signal is allowed based on last signal"""
        try:
            async with self.get_session() as session:
                result = await session.execute(
                    f"SELECT direction FROM last_signals WHERE coin = '{coin}' AND timeframe = '{timeframe}' ORDER BY timestamp DESC LIMIT 1"
                )
                row = result.fetchone()
                
                if not row:
                    return True
                
                last_direction = row[0]
                
                if last_direction != direction:
                    return True
                
                return False
                
        except Exception as e:
            logger.error(f"Failed to check signal: {e}")
            return False
    
    async def log_scan(self, tokens_scanned: int, signals_generated: int, errors: int, status: str, error_msg: str = None):
        """Log scanning operation"""
        try:
            async with self.get_session() as session:
                scan_log = ScanLog(
                    scan_start=datetime.utcnow(),
                    scan_end=datetime.utcnow(),
                    tokens_scanned=tokens_scanned,
                    signals_generated=signals_generated,
                    errors_encountered=errors,
                    status=status,
                    error_message=error_msg
                )
                session.add(scan_log)
                await session.commit()
        except Exception as e:
            logger.error(f"Failed to log scan: {e}")

db_manager = DatabaseManager()
