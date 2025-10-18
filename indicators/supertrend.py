"""
SuperTrend Indicator
Converted from TradingView SuperTrend Strategy Pine Script
"""

import pandas as pd
import numpy as np

class SuperTrend:
    """SuperTrend trend-following indicator"""
    
    def __init__(self, atr_period: int = 10, multiplier: float = 3.0):
        self.atr_period = atr_period
        self.multiplier = multiplier
    
    def calculate(self, df: pd.DataFrame) -> dict:
        """
        Calculate SuperTrend indicator
        
        Returns dict with:
        - trend: 'bullish' or 'bearish'
        - supertrend_value: current supertrend level
        - is_trending: whether in strong trend
        """
        result = {
            'trend': 'neutral',
            'supertrend_value': None,
            'is_trending': False,
            'trend_strength': 0.0
        }
        
        if len(df) < self.atr_period + 1:
            return result
        
        high = df['high'].values
        low = df['low'].values
        close = df['close'].values
        
        atr = self._calculate_atr(high, low, close)
        
        if len(atr) < 2:
            return result
        
        hl2 = (high + low) / 2
        
        basic_upperband = hl2 + (self.multiplier * atr)
        basic_lowerband = hl2 - (self.multiplier * atr)
        
        final_upperband = np.zeros(len(close))
        final_lowerband = np.zeros(len(close))
        supertrend = np.zeros(len(close))
        direction = np.ones(len(close))
        
        final_upperband[0] = basic_upperband[0]
        final_lowerband[0] = basic_lowerband[0]
        
        for i in range(1, len(close)):
            final_upperband[i] = basic_upperband[i] if (basic_upperband[i] < final_upperband[i-1] or close[i-1] > final_upperband[i-1]) else final_upperband[i-1]
            final_lowerband[i] = basic_lowerband[i] if (basic_lowerband[i] > final_lowerband[i-1] or close[i-1] < final_lowerband[i-1]) else final_lowerband[i-1]
            
            if close[i] <= final_upperband[i]:
                direction[i] = -1
            elif close[i] >= final_lowerband[i]:
                direction[i] = 1
            else:
                direction[i] = direction[i-1]
            
            supertrend[i] = final_lowerband[i] if direction[i] == 1 else final_upperband[i]
        
        current_trend = 'bullish' if direction[-1] == 1 else 'bearish'
        current_supertrend = supertrend[-1]
        
        trend_strength = self._calculate_trend_strength(close, direction)
        is_trending = trend_strength > 0.6
        
        result['trend'] = current_trend
        result['supertrend_value'] = current_supertrend
        result['is_trending'] = is_trending
        result['trend_strength'] = trend_strength
        
        return result
    
    def _calculate_atr(self, high, low, close) -> np.ndarray:
        """Calculate Average True Range"""
        tr = np.zeros(len(close))
        
        tr[0] = high[0] - low[0]
        
        for i in range(1, len(close)):
            hl = high[i] - low[i]
            hc = abs(high[i] - close[i-1])
            lc = abs(low[i] - close[i-1])
            tr[i] = max(hl, hc, lc)
        
        atr = np.zeros(len(close))
        atr[self.atr_period-1] = np.mean(tr[:self.atr_period])
        
        for i in range(self.atr_period, len(close)):
            atr[i] = (atr[i-1] * (self.atr_period - 1) + tr[i]) / self.atr_period
        
        return atr
    
    def _calculate_trend_strength(self, close, direction) -> float:
        """Calculate trend strength (0-1)"""
        if len(direction) < 20:
            return 0.0
        
        recent_direction = direction[-20:]
        consistency = np.sum(recent_direction == direction[-1]) / len(recent_direction)
        
        recent_closes = close[-20:]
        price_momentum = abs(recent_closes[-1] - recent_closes[0]) / recent_closes[0]
        price_momentum = min(price_momentum * 10, 1.0)
        
        strength = (consistency * 0.7) + (price_momentum * 0.3)
        
        return strength
    
    def get_atr_value(self, df: pd.DataFrame) -> float:
        """Get current ATR value for stop loss calculation"""
        if len(df) < self.atr_period + 1:
            return 0.0
        
        high = df['high'].values
        low = df['low'].values
        close = df['close'].values
        
        atr = self._calculate_atr(high, low, close)
        
        return atr[-1] if len(atr) > 0 else 0.0
