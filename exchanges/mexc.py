"""
MEXC Exchange Integration
"""

import ccxt
import pandas as pd
import logging
from typing import Optional
from config import settings

logger = logging.getLogger(__name__)

class MEXCExchange:
    """MEXC exchange connector"""
    
    def __init__(self):
        self.exchange = None
        self.initialize()
    
    def initialize(self):
        """Initialize MEXC connection"""
        try:
            self.exchange = ccxt.mexc({
                'apiKey': settings.MEXC_API_KEY,
                'secret': settings.MEXC_API_SECRET,
                'enableRateLimit': True,
                'options': {
                    'defaultType': 'swap',
                }
            })
            logger.info("MEXC exchange initialized")
        except Exception as e:
            logger.error(f"Failed to initialize MEXC: {e}")
            raise
    
    async def get_ohlcv(self, symbol: str, timeframe: str, limit: int = 500) -> Optional[pd.DataFrame]:
        """
        Get OHLCV data for symbol
        
        Args:
            symbol: Trading pair (e.g. 'BTC/USDT')
            timeframe: Timeframe (e.g. '15m', '1h', '4h')
            limit: Number of candles
        
        Returns:
            DataFrame with OHLCV data or None
        """
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            
            if not ohlcv:
                return None
            
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            
            return df
            
        except Exception as e:
            logger.error(f"Error fetching OHLCV for {symbol}: {e}")
            return None
    
    async def get_ticker(self, symbol: str) -> Optional[dict]:
        """Get ticker data for symbol"""
        try:
            ticker = self.exchange.fetch_ticker(symbol)
            return ticker
        except Exception as e:
            logger.error(f"Error fetching ticker for {symbol}: {e}")
            return None
    
    async def get_24h_volume(self, symbol: str) -> Optional[float]:
        """Get 24h volume in USDT"""
        try:
            ticker = await self.get_ticker(symbol)
            if ticker and 'quoteVolume' in ticker:
                return ticker['quoteVolume']
            return None
        except Exception as e:
            logger.error(f"Error getting volume for {symbol}: {e}")
            return None
    
    async def check_symbol_exists(self, symbol: str) -> bool:
        """Check if symbol exists on exchange"""
        try:
            self.exchange.load_markets()
            return symbol in self.exchange.markets
        except Exception as e:
            logger.error(f"Error checking symbol {symbol}: {e}")
            return False
    
    def get_all_futures_symbols(self) -> list:
        """Get all available futures trading pairs"""
        try:
            self.exchange.load_markets()
            symbols = [s for s in self.exchange.markets if '/USDT' in s and self.exchange.markets[s].get('swap', False)]
            return symbols
        except Exception as e:
            logger.error(f"Error getting futures symbols: {e}")
            return []
