"""
Order Blocks Indicator
Converted from LuxAlgo Order Blocks & Breaker Blocks Pine Script
"""

import pandas as pd
import numpy as np
from typing import List, Tuple, Optional

class OrderBlocks:
    """Detect Order Blocks and Breaker Blocks"""
    
    def __init__(self, swing_length: int = 10):
        self.swing_length = swing_length
    
    def detect_order_blocks(self, df: pd.DataFrame) -> dict:
        """
        Detect bullish and bearish order blocks
        
        Order Block = Zone before strong impulsive move
        Bullish OB = Last down candle before strong up move
        Bearish OB = Last up candle before strong down move
        """
        result = {
            'bullish_ob': None,
            'bearish_ob': None,
            'ob_detected': False,
            'ob_price': None,
            'ob_type': None
        }
        
        if len(df) < self.swing_length * 2:
            return result
        
        high = df['high'].values
        low = df['low'].values
        close = df['close'].values
        open_price = df['open'].values
        
        bullish_ob = self._find_bullish_ob(high, low, close, open_price)
        bearish_ob = self._find_bearish_ob(high, low, close, open_price)
        
        if bullish_ob:
            result['bullish_ob'] = bullish_ob
            result['ob_detected'] = True
            result['ob_price'] = bullish_ob['zone_high']
            result['ob_type'] = 'bullish'
        
        if bearish_ob:
            result['bearish_ob'] = bearish_ob
            result['ob_detected'] = True
            result['ob_price'] = bearish_ob['zone_low']
            result['ob_type'] = 'bearish'
        
        return result
    
    def _find_bullish_ob(self, high, low, close, open_price) -> Optional[dict]:
        """Find bullish order block (support zone before rally)"""
        for i in range(len(close) - self.swing_length, len(close) - 1):
            if close[i] < open_price[i]:
                impulsive_move = False
                for j in range(i + 1, min(i + self.swing_length, len(close))):
                    if close[j] > close[i] and (close[j] - close[i]) / close[i] > 0.01:
                        impulsive_move = True
                        break
                
                if impulsive_move:
                    return {
                        'zone_low': min(open_price[i], close[i]),
                        'zone_high': max(open_price[i], close[i]),
                        'candle_index': i,
                        'strength': self._calculate_ob_strength(high, low, close, i, 'bullish')
                    }
        
        return None
    
    def _find_bearish_ob(self, high, low, close, open_price) -> Optional[dict]:
        """Find bearish order block (resistance zone before drop)"""
        for i in range(len(close) - self.swing_length, len(close) - 1):
            if close[i] > open_price[i]:
                impulsive_move = False
                for j in range(i + 1, min(i + self.swing_length, len(close))):
                    if close[j] < close[i] and (close[i] - close[j]) / close[i] > 0.01:
                        impulsive_move = True
                        break
                
                if impulsive_move:
                    return {
                        'zone_low': min(open_price[i], close[i]),
                        'zone_high': max(open_price[i], close[i]),
                        'candle_index': i,
                        'strength': self._calculate_ob_strength(high, low, close, i, 'bearish')
                    }
        
        return None
    
    def _calculate_ob_strength(self, high, low, close, index, ob_type: str) -> float:
        """Calculate order block strength (0-1)"""
        if index + 5 >= len(close):
            return 0.5
        
        if ob_type == 'bullish':
            subsequent_highs = high[index+1:index+6]
            strength = sum(1 for h in subsequent_highs if h > high[index]) / 5
        else:
            subsequent_lows = low[index+1:index+6]
            strength = sum(1 for l in subsequent_lows if l < low[index]) / 5
        
        return strength
    
    def detect_breaker_blocks(self, df: pd.DataFrame, order_blocks: dict) -> dict:
        """
        Detect breaker blocks (failed order blocks that reverse)
        Bullish OB that breaks down becomes Bearish BB
        Bearish OB that breaks up becomes Bullish BB
        """
        result = {
            'bullish_bb': None,
            'bearish_bb': None,
            'bb_detected': False
        }
        
        if not order_blocks['ob_detected']:
            return result
        
        close = df['close'].values
        
        if order_blocks['bullish_ob']:
            ob = order_blocks['bullish_ob']
            if close[-1] < ob['zone_low']:
                result['bearish_bb'] = {
                    'zone_low': ob['zone_low'],
                    'zone_high': ob['zone_high'],
                    'type': 'broken_support'
                }
                result['bb_detected'] = True
        
        if order_blocks['bearish_ob']:
            ob = order_blocks['bearish_ob']
            if close[-1] > ob['zone_high']:
                result['bullish_bb'] = {
                    'zone_low': ob['zone_low'],
                    'zone_high': ob['zone_high'],
                    'type': 'broken_resistance'
                }
                result['bb_detected'] = True
        
        return result
