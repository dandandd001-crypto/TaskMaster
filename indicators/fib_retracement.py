"""
Fibonacci Retracement & Extension Calculator
Converted from Auto Fib Retracement Pine Script
"""

import pandas as pd
import numpy as np
from typing import Optional

class FibonacciRetracement:
    """Calculate Fibonacci retracement and extension levels"""
    
    def __init__(self):
        self.retracement_levels = [0.236, 0.382, 0.5, 0.618, 0.786]
        self.extension_levels = [1.272, 1.414, 1.618, 2.0, 2.272, 2.618]
    
    def calculate_levels(self, df: pd.DataFrame, direction: str = 'auto') -> dict:
        """
        Calculate Fibonacci levels for current trend
        
        direction: 'long' (bullish), 'short' (bearish), or 'auto' (detect automatically)
        """
        result = {
            'direction': direction,
            'swing_high': None,
            'swing_low': None,
            'retracements': {},
            'extensions': {},
            'current_level': None,
            'at_fib_level': False
        }
        
        if len(df) < 20:
            return result
        
        high = df['high'].values
        low = df['low'].values
        close = df['close'].values
        
        if direction == 'auto':
            direction = self._detect_direction(close)
        
        result['direction'] = direction
        
        if direction == 'long':
            swing_low = min(low[-50:]) if len(low) >= 50 else min(low)
            swing_high = max(high[-50:]) if len(high) >= 50 else max(high)
            
            result['swing_low'] = swing_low
            result['swing_high'] = swing_high
            
            range_size = swing_high - swing_low
            
            for level in self.retracement_levels:
                result['retracements'][level] = swing_high - (range_size * level)
            
            for level in self.extension_levels:
                result['extensions'][level] = swing_high + (range_size * (level - 1))
            
            current_fib_level = self._get_current_fib_level(
                close[-1], swing_low, swing_high, 'long'
            )
            result['current_level'] = current_fib_level
            result['at_fib_level'] = current_fib_level is not None
        
        else:
            swing_high = max(high[-50:]) if len(high) >= 50 else max(high)
            swing_low = min(low[-50:]) if len(low) >= 50 else min(low)
            
            result['swing_high'] = swing_high
            result['swing_low'] = swing_low
            
            range_size = swing_high - swing_low
            
            for level in self.retracement_levels:
                result['retracements'][level] = swing_low + (range_size * level)
            
            for level in self.extension_levels:
                result['extensions'][level] = swing_low - (range_size * (level - 1))
            
            current_fib_level = self._get_current_fib_level(
                close[-1], swing_low, swing_high, 'short'
            )
            result['current_level'] = current_fib_level
            result['at_fib_level'] = current_fib_level is not None
        
        return result
    
    def _detect_direction(self, close) -> str:
        """Detect current trend direction"""
        if len(close) < 20:
            return 'long'
        
        recent_closes = close[-20:]
        sma = np.mean(recent_closes)
        
        if close[-1] > sma and close[-1] > close[-10]:
            return 'long'
        else:
            return 'short'
    
    def _get_current_fib_level(self, current_price: float, swing_low: float, 
                                swing_high: float, direction: str) -> Optional[float]:
        """Check if current price is at a Fibonacci level"""
        range_size = swing_high - swing_low
        tolerance = range_size * 0.01
        
        if direction == 'long':
            for level in self.retracement_levels:
                fib_price = swing_high - (range_size * level)
                if abs(current_price - fib_price) <= tolerance:
                    return level
        else:
            for level in self.retracement_levels:
                fib_price = swing_low + (range_size * level)
                if abs(current_price - fib_price) <= tolerance:
                    return level
        
        return None
    
    def get_entry_zone(self, df: pd.DataFrame, direction: str) -> dict:
        """Get ideal entry zone based on Fibonacci retracement"""
        fib_levels = self.calculate_levels(df, direction)
        
        result = {
            'entry_low': None,
            'entry_high': None,
            'entry_fib_level': None
        }
        
        if direction == 'long':
            fib_618 = fib_levels['retracements'].get(0.618)
            fib_786 = fib_levels['retracements'].get(0.786)
            
            if fib_618 and fib_786:
                result['entry_low'] = fib_786
                result['entry_high'] = fib_618
                result['entry_fib_level'] = '0.618-0.786'
        
        else:
            fib_618 = fib_levels['retracements'].get(0.618)
            fib_786 = fib_levels['retracements'].get(0.786)
            
            if fib_618 and fib_786:
                result['entry_low'] = fib_618
                result['entry_high'] = fib_786
                result['entry_fib_level'] = '0.618-0.786'
        
        return result
    
    def get_take_profit_levels(self, df: pd.DataFrame, direction: str) -> dict:
        """Get take profit levels using Fibonacci extensions"""
        fib_levels = self.calculate_levels(df, direction)
        
        result = {
            'tp1': None,
            'tp2': None,
            'tp3': None,
            'tp1_level': None,
            'tp2_level': None,
            'tp3_level': None
        }
        
        if direction == 'long':
            result['tp1'] = fib_levels['extensions'].get(1.272)
            result['tp2'] = fib_levels['extensions'].get(1.618)
            result['tp3'] = fib_levels['extensions'].get(2.618)
            result['tp1_level'] = '1.272'
            result['tp2_level'] = '1.618'
            result['tp3_level'] = '2.618'
        
        else:
            result['tp1'] = fib_levels['extensions'].get(1.272)
            result['tp2'] = fib_levels['extensions'].get(1.618)
            result['tp3'] = fib_levels['extensions'].get(2.618)
            result['tp1_level'] = '1.272'
            result['tp2_level'] = '1.618'
            result['tp3_level'] = '2.618'
        
        return result
