"""
Market Scanner
Scans multiple tokens in batches across multiple timeframes
"""

import asyncio
import logging
from typing import List
import pandas as pd
from exchanges import MEXCExchange
from core.signal_generator import SignalGenerator
from notifications import TelegramNotifier
from utils import TokenParser
from config import settings

logger = logging.getLogger(__name__)

class MarketScanner:
    """Scan market for trading signals"""
    
    def __init__(self):
        self.exchange = MEXCExchange()
        self.signal_generator = SignalGenerator()
        self.telegram = TelegramNotifier()
        self.token_parser = TokenParser()
        self.tokens = []
    
    def load_tokens(self):
        """Load tokens from watchlist"""
        self.tokens = self.token_parser.parse_watchlist('config/watchlist.txt')
        logger.info(f"Loaded {len(self.tokens)} tokens from watchlist")
        return self.tokens
    
    async def scan_all_tokens(self):
        """Scan all tokens in batches"""
        if not self.tokens:
            self.load_tokens()
        
        if not self.tokens:
            logger.warning("No tokens to scan")
            return
        
        logger.info(f"Starting scan of {len(self.tokens)} tokens")
        
        batch_size = settings.BATCH_SIZE
        total_batches = (len(self.tokens) + batch_size - 1) // batch_size
        
        signals_generated = 0
        errors_encountered = 0
        
        for batch_num in range(total_batches):
            start_idx = batch_num * batch_size
            end_idx = min(start_idx + batch_size, len(self.tokens))
            batch = self.tokens[start_idx:end_idx]
            
            logger.info(f"Processing batch {batch_num + 1}/{total_batches} ({len(batch)} tokens)")
            
            batch_results = await self._scan_batch(batch)
            signals_generated += batch_results['signals']
            errors_encountered += batch_results['errors']
            
            if batch_num < total_batches - 1:
                logger.info(f"Waiting {settings.BATCH_INTERVAL}s before next batch...")
                await asyncio.sleep(settings.BATCH_INTERVAL)
        
        logger.info(f"Scan complete: {signals_generated} signals, {errors_encountered} errors")
        
        return {
            'tokens_scanned': len(self.tokens),
            'signals_generated': signals_generated,
            'errors_encountered': errors_encountered
        }
    
    async def _scan_batch(self, tokens: List[str]) -> dict:
        """Scan batch of tokens"""
        signals = 0
        errors = 0
        
        tasks = []
        for token in tokens:
            task = self._scan_token(token)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in results:
            if isinstance(result, Exception):
                errors += 1
            elif result:
                signals += result
        
        return {'signals': signals, 'errors': errors}
    
    async def _scan_token(self, token: str) -> int:
        """Scan single token across all timeframes"""
        try:
            volume = await self.exchange.get_24h_volume(token)
            
            if volume is None or volume < settings.MIN_DAILY_VOLUME_USD:
                logger.debug(f"Skipping {token}: volume too low ({volume})")
                return 0
            
            signals_count = 0
            
            for timeframe in settings.ALL_TIMEFRAMES:
                df = await self.exchange.get_ohlcv(token, timeframe, limit=500)
                
                if df is None or len(df) < 50:
                    continue
                
                signal = await self.signal_generator.generate_signal(
                    token, df, timeframe, 'MEXC'
                )
                
                if signal:
                    await self.telegram.send_signal(signal)
                    signals_count += 1
                    logger.info(f"✅ Signal: {token} {signal['direction']} {timeframe} ({signal['confidence']}/10)")
            
            return signals_count
            
        except Exception as e:
            logger.error(f"Error scanning {token}: {e}")
            return 0
    
    async def scan_single_token(self, token: str, timeframe: str = None):
        """Scan single token on specific timeframe or all timeframes"""
        token = self.token_parser.parse(token)
        
        if not token:
            logger.error(f"Invalid token format")
            return
        
        timeframes = [timeframe] if timeframe else settings.ALL_TIMEFRAMES
        
        for tf in timeframes:
            try:
                df = await self.exchange.get_ohlcv(token, tf, limit=500)
                
                if df is None or len(df) < 50:
                    logger.warning(f"Insufficient data for {token} {tf}")
                    continue
                
                signal = await self.signal_generator.generate_signal(
                    token, df, tf, 'MEXC'
                )
                
                if signal:
                    await self.telegram.send_signal(signal)
                    logger.info(f"✅ Signal: {token} {signal['direction']} {tf} ({signal['confidence']}/10)")
                else:
                    logger.info(f"No signal for {token} {tf}")
                    
            except Exception as e:
                logger.error(f"Error scanning {token} {tf}: {e}")
