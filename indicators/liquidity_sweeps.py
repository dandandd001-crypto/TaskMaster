"""
Liquidity Sweeps & Pools Indicator
Converted from LuxAlgo Liquidity Sweeps Pine Script
"""

import pandas as pd
import numpy as np
from typing import List, Optional

class LiquiditySweeps:
    """Detect liquidity sweeps and liquidity pools"""
    
    def __init__(self, swing_length: int = 10, sweep_threshold: float = 0.002):
        self.swing_length = swing_length
        self.sweep_threshold = sweep_threshold
    
    def detect_liquidity_sweeps(self, df: pd.DataFrame) -> dict:
        """
        Detect liquidity sweeps (stop hunts)
        
        Bullish Sweep = Price wicks below recent low then reverses up (hunt sell stops)
        Bearish Sweep = Price wicks above recent high then reverses down (hunt buy stops)
        """
        result = {
            'bullish_sweep': None,
            'bearish_sweep': None,
            'sweep_detected': False,
            'sweep_type': None,
            'sweep_price': None
        }
        
        if len(df) < self.swing_length * 2:
            return result
        
        high = df['high'].values
        low = df['low'].values
        close = df['close'].values
        
        bullish_sweep = self._find_bullish_sweep(high, low, close)
        bearish_sweep = self._find_bearish_sweep(high, low, close)
        
        if bullish_sweep:
            result['bullish_sweep'] = bullish_sweep
            result['sweep_detected'] = True
            result['sweep_type'] = 'bullish'
            result['sweep_price'] = bullish_sweep['sweep_low']
        
        if bearish_sweep:
            result['bearish_sweep'] = bearish_sweep
            result['sweep_detected'] = True
            result['sweep_type'] = 'bearish'
            result['sweep_price'] = bearish_sweep['sweep_high']
        
        return result
    
    def _find_bullish_sweep(self, high, low, close) -> Optional[dict]:
        """Find bullish liquidity sweep (wick below support then reversal)"""
        recent_low = min(low[-self.swing_length:])
        recent_low_index = len(low) - 1 - list(reversed(low[-self.swing_length:])).index(recent_low)
        
        for i in range(len(low) - 5, len(low)):
            if low[i] < recent_low:
                sweep_amount = (recent_low - low[i]) / recent_low
                
                if sweep_amount >= self.sweep_threshold:
                    if close[i] > low[i] + (high[i] - low[i]) * 0.5:
                        return {
                            'sweep_low': low[i],
                            'previous_low': recent_low,
                            'sweep_percentage': sweep_amount,
                            'candle_index': i,
                            'strength': self._calculate_sweep_strength(close, i, 'bullish')
                        }
        
        return None
    
    def _find_bearish_sweep(self, high, low, close) -> Optional[dict]:
        """Find bearish liquidity sweep (wick above resistance then reversal)"""
        recent_high = max(high[-self.swing_length:])
        recent_high_index = len(high) - 1 - list(reversed(high[-self.swing_length:])).index(recent_high)
        
        for i in range(len(high) - 5, len(high)):
            if high[i] > recent_high:
                sweep_amount = (high[i] - recent_high) / recent_high
                
                if sweep_amount >= self.sweep_threshold:
                    if close[i] < high[i] - (high[i] - low[i]) * 0.5:
                        return {
                            'sweep_high': high[i],
                            'previous_high': recent_high,
                            'sweep_percentage': sweep_amount,
                            'candle_index': i,
                            'strength': self._calculate_sweep_strength(close, i, 'bearish')
                        }
        
        return None
    
    def _calculate_sweep_strength(self, close, index, sweep_type: str) -> float:
        """Calculate sweep strength based on reversal (0-1)"""
        if index + 3 >= len(close):
            return 0.5
        
        if sweep_type == 'bullish':
            reversal_strength = (close[index+1] - close[index]) / close[index]
            return min(reversal_strength * 10, 1.0)
        else:
            reversal_strength = (close[index] - close[index+1]) / close[index]
            return min(reversal_strength * 10, 1.0)
    
    def detect_liquidity_pools(self, df: pd.DataFrame) -> dict:
        """
        Detect liquidity pools (areas with clustered swing highs/lows)
        These are zones where many stop losses are likely placed
        """
        result = {
            'support_pools': [],
            'resistance_pools': [],
            'nearest_support_pool': None,
            'nearest_resistance_pool': None
        }
        
        if len(df) < self.swing_length * 3:
            return result
        
        high = df['high'].values
        low = df['low'].values
        
        support_pools = self._find_support_pools(low)
        resistance_pools = self._find_resistance_pools(high)
        
        result['support_pools'] = support_pools
        result['resistance_pools'] = resistance_pools
        
        if support_pools:
            result['nearest_support_pool'] = support_pools[-1]
        
        if resistance_pools:
            result['nearest_resistance_pool'] = resistance_pools[-1]
        
        return result
    
    def _find_support_pools(self, low) -> List[dict]:
        """Find support liquidity pools (clustered swing lows)"""
        pools = []
        swing_lows = self._find_swing_lows(low)
        
        for i in range(len(swing_lows) - 1):
            current_low = swing_lows[i]
            similar_lows = [current_low]
            
            for j in range(i + 1, len(swing_lows)):
                if abs(swing_lows[j] - current_low) / current_low < 0.005:
                    similar_lows.append(swing_lows[j])
            
            if len(similar_lows) >= 2:
                pools.append({
                    'level': np.mean(similar_lows),
                    'cluster_size': len(similar_lows),
                    'range': (min(similar_lows), max(similar_lows)),
                    'type': 'support'
                })
        
        return pools
    
    def _find_resistance_pools(self, high) -> List[dict]:
        """Find resistance liquidity pools (clustered swing highs)"""
        pools = []
        swing_highs = self._find_swing_highs(high)
        
        for i in range(len(swing_highs) - 1):
            current_high = swing_highs[i]
            similar_highs = [current_high]
            
            for j in range(i + 1, len(swing_highs)):
                if abs(swing_highs[j] - current_high) / current_high < 0.005:
                    similar_highs.append(swing_highs[j])
            
            if len(similar_highs) >= 2:
                pools.append({
                    'level': np.mean(similar_highs),
                    'cluster_size': len(similar_highs),
                    'range': (min(similar_highs), max(similar_highs)),
                    'type': 'resistance'
                })
        
        return pools
    
    def _find_swing_lows(self, low) -> List[float]:
        """Find swing low points"""
        swing_lows = []
        for i in range(self.swing_length, len(low) - self.swing_length):
            is_swing_low = True
            for j in range(i - self.swing_length, i + self.swing_length + 1):
                if j != i and low[j] < low[i]:
                    is_swing_low = False
                    break
            if is_swing_low:
                swing_lows.append(low[i])
        return swing_lows
    
    def _find_swing_highs(self, high) -> List[float]:
        """Find swing high points"""
        swing_highs = []
        for i in range(self.swing_length, len(high) - self.swing_length):
            is_swing_high = True
            for j in range(i - self.swing_length, i + self.swing_length + 1):
                if j != i and high[j] > high[i]:
                    is_swing_high = False
                    break
            if is_swing_high:
                swing_highs.append(high[i])
        return swing_highs
