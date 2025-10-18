"""
Market Structure Indicator (BOS/CHoCH)
Converted from LuxAlgo Pure Price Action Structures Pine Script
"""

import pandas as pd
import numpy as np
from typing import List, Optional

class MarketStructure:
    """Detect Break of Structure (BOS) and Change of Character (CHoCH)"""
    
    def __init__(self, swing_length: int = 10):
        self.swing_length = swing_length
    
    def analyze_market_structure(self, df: pd.DataFrame) -> dict:
        """
        Analyze market structure and detect BOS/CHoCH
        
        BOS = Price breaks previous high in uptrend or previous low in downtrend
        CHoCH = Trend change - price breaks previous low in uptrend or previous high in downtrend
        """
        result = {
            'trend': 'neutral',
            'bos_detected': False,
            'choch_detected': False,
            'bos_type': None,
            'choch_type': None,
            'structure_shift': False,
            'swing_highs': [],
            'swing_lows': []
        }
        
        if len(df) < self.swing_length * 3:
            return result
        
        high = df['high'].values
        low = df['low'].values
        close = df['close'].values
        
        swing_highs = self._find_swing_highs(high)
        swing_lows = self._find_swing_lows(low)
        
        result['swing_highs'] = swing_highs
        result['swing_lows'] = swing_lows
        
        if len(swing_highs) < 2 or len(swing_lows) < 2:
            return result
        
        trend = self._determine_trend(swing_highs, swing_lows)
        result['trend'] = trend
        
        bos_result = self._detect_bos(high, low, close, swing_highs, swing_lows, trend)
        if bos_result:
            result['bos_detected'] = True
            result['bos_type'] = bos_result['type']
        
        choch_result = self._detect_choch(high, low, close, swing_highs, swing_lows, trend)
        if choch_result:
            result['choch_detected'] = True
            result['choch_type'] = choch_result['type']
            result['structure_shift'] = True
        
        return result
    
    def _find_swing_highs(self, high) -> List[dict]:
        """Find swing high pivots"""
        swing_highs = []
        for i in range(self.swing_length, len(high) - self.swing_length):
            is_swing_high = True
            for j in range(i - self.swing_length, i + self.swing_length + 1):
                if j != i and high[j] >= high[i]:
                    is_swing_high = False
                    break
            if is_swing_high:
                swing_highs.append({
                    'price': high[i],
                    'index': i
                })
        return swing_highs
    
    def _find_swing_lows(self, low) -> List[dict]:
        """Find swing low pivots"""
        swing_lows = []
        for i in range(self.swing_length, len(low) - self.swing_length):
            is_swing_low = True
            for j in range(i - self.swing_length, i + self.swing_length + 1):
                if j != i and low[j] <= low[i]:
                    is_swing_low = False
                    break
            if is_swing_low:
                swing_lows.append({
                    'price': low[i],
                    'index': i
                })
        return swing_lows
    
    def _determine_trend(self, swing_highs: List[dict], swing_lows: List[dict]) -> str:
        """Determine current trend based on swing structure"""
        if len(swing_highs) < 2 or len(swing_lows) < 2:
            return 'neutral'
        
        recent_highs = swing_highs[-3:] if len(swing_highs) >= 3 else swing_highs
        recent_lows = swing_lows[-3:] if len(swing_lows) >= 3 else swing_lows
        
        higher_highs = all(recent_highs[i]['price'] < recent_highs[i+1]['price'] 
                          for i in range(len(recent_highs)-1))
        higher_lows = all(recent_lows[i]['price'] < recent_lows[i+1]['price'] 
                         for i in range(len(recent_lows)-1))
        
        lower_highs = all(recent_highs[i]['price'] > recent_highs[i+1]['price'] 
                         for i in range(len(recent_highs)-1))
        lower_lows = all(recent_lows[i]['price'] > recent_lows[i+1]['price'] 
                        for i in range(len(recent_lows)-1))
        
        if higher_highs and higher_lows:
            return 'bullish'
        elif lower_highs and lower_lows:
            return 'bearish'
        else:
            return 'neutral'
    
    def _detect_bos(self, high, low, close, swing_highs, swing_lows, trend) -> Optional[dict]:
        """Detect Break of Structure"""
        if trend == 'bullish':
            if len(swing_highs) >= 2:
                last_high = swing_highs[-1]['price']
                if close[-1] > last_high:
                    return {
                        'type': 'bullish',
                        'level': last_high,
                        'current_price': close[-1]
                    }
        
        elif trend == 'bearish':
            if len(swing_lows) >= 2:
                last_low = swing_lows[-1]['price']
                if close[-1] < last_low:
                    return {
                        'type': 'bearish',
                        'level': last_low,
                        'current_price': close[-1]
                    }
        
        return None
    
    def _detect_choch(self, high, low, close, swing_highs, swing_lows, trend) -> Optional[dict]:
        """Detect Change of Character (trend reversal signal)"""
        if trend == 'bullish':
            if len(swing_lows) >= 2:
                last_low = swing_lows[-1]['price']
                if close[-1] < last_low:
                    return {
                        'type': 'bearish_choch',
                        'level': last_low,
                        'current_price': close[-1],
                        'reversal_signal': True
                    }
        
        elif trend == 'bearish':
            if len(swing_highs) >= 2:
                last_high = swing_highs[-1]['price']
                if close[-1] > last_high:
                    return {
                        'type': 'bullish_choch',
                        'level': last_high,
                        'current_price': close[-1],
                        'reversal_signal': True
                    }
        
        return None
    
    def is_higher_high(self, swing_highs: List[dict]) -> bool:
        """Check if making higher highs"""
        if len(swing_highs) < 2:
            return False
        return swing_highs[-1]['price'] > swing_highs[-2]['price']
    
    def is_higher_low(self, swing_lows: List[dict]) -> bool:
        """Check if making higher lows"""
        if len(swing_lows) < 2:
            return False
        return swing_lows[-1]['price'] > swing_lows[-2]['price']
    
    def is_lower_high(self, swing_highs: List[dict]) -> bool:
        """Check if making lower highs"""
        if len(swing_highs) < 2:
            return False
        return swing_highs[-1]['price'] < swing_highs[-2]['price']
    
    def is_lower_low(self, swing_lows: List[dict]) -> bool:
        """Check if making lower lows"""
        if len(swing_lows) < 2:
            return False
        return swing_lows[-1]['price'] < swing_lows[-2]['price']
