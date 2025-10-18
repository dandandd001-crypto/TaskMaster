"""
Fair Value Gaps (FVG) Indicator
Converted from LuxAlgo Fair Value Gaps Pine Script
"""

import pandas as pd
import numpy as np
from typing import List, Optional

class FairValueGaps:
    """Detect Fair Value Gaps (imbalances in price action)"""
    
    def __init__(self, min_gap_percentage: float = 0.001):
        self.min_gap_percentage = min_gap_percentage
    
    def detect_fvg(self, df: pd.DataFrame) -> dict:
        """
        Detect Fair Value Gaps
        
        Bullish FVG = Gap between candle 1 high and candle 3 low (unfilled demand zone)
        Bearish FVG = Gap between candle 1 low and candle 3 high (unfilled supply zone)
        """
        result = {
            'bullish_fvg': [],
            'bearish_fvg': [],
            'active_bullish_fvg': None,
            'active_bearish_fvg': None,
            'fvg_detected': False
        }
        
        if len(df) < 3:
            return result
        
        high = df['high'].values
        low = df['low'].values
        close = df['close'].values
        
        bullish_fvgs = self._find_bullish_fvg(high, low, close)
        bearish_fvgs = self._find_bearish_fvg(high, low, close)
        
        result['bullish_fvg'] = bullish_fvgs
        result['bearish_fvg'] = bearish_fvgs
        
        if bullish_fvgs:
            result['active_bullish_fvg'] = bullish_fvgs[-1]
            result['fvg_detected'] = True
        
        if bearish_fvgs:
            result['active_bearish_fvg'] = bearish_fvgs[-1]
            result['fvg_detected'] = True
        
        return result
    
    def _find_bullish_fvg(self, high, low, close) -> List[dict]:
        """Find bullish fair value gaps (demand zones)"""
        fvgs = []
        
        for i in range(len(close) - 3):
            candle1_high = high[i]
            candle3_low = low[i + 2]
            
            if candle3_low > candle1_high:
                gap_size = candle3_low - candle1_high
                gap_percentage = gap_size / candle1_high
                
                if gap_percentage >= self.min_gap_percentage:
                    is_filled = self._check_if_filled(low, i + 3, candle3_low, candle1_high)
                    
                    fvgs.append({
                        'top': candle3_low,
                        'bottom': candle1_high,
                        'gap_size': gap_size,
                        'gap_percentage': gap_percentage,
                        'candle_index': i,
                        'filled': is_filled,
                        'type': 'bullish'
                    })
        
        return [fvg for fvg in fvgs if not fvg['filled']]
    
    def _find_bearish_fvg(self, high, low, close) -> List[dict]:
        """Find bearish fair value gaps (supply zones)"""
        fvgs = []
        
        for i in range(len(close) - 3):
            candle1_low = low[i]
            candle3_high = high[i + 2]
            
            if candle3_high < candle1_low:
                gap_size = candle1_low - candle3_high
                gap_percentage = gap_size / candle1_low
                
                if gap_percentage >= self.min_gap_percentage:
                    is_filled = self._check_if_filled(high, i + 3, candle1_low, candle3_high)
                    
                    fvgs.append({
                        'top': candle1_low,
                        'bottom': candle3_high,
                        'gap_size': gap_size,
                        'gap_percentage': gap_percentage,
                        'candle_index': i,
                        'filled': is_filled,
                        'type': 'bearish'
                    })
        
        return [fvg for fvg in fvgs if not fvg['filled']]
    
    def _check_if_filled(self, price_array, start_index, top, bottom) -> bool:
        """Check if FVG has been filled by subsequent price action"""
        for i in range(start_index, len(price_array)):
            if bottom <= price_array[i] <= top:
                return True
        return False
    
    def get_nearest_fvg(self, df: pd.DataFrame, current_price: float, direction: str) -> Optional[dict]:
        """Get nearest unfilled FVG in specified direction"""
        fvg_data = self.detect_fvg(df)
        
        if direction == 'long':
            bullish_fvgs = fvg_data['bullish_fvg']
            if not bullish_fvgs:
                return None
            
            nearest = None
            min_distance = float('inf')
            
            for fvg in bullish_fvgs:
                if fvg['top'] < current_price:
                    distance = current_price - fvg['top']
                    if distance < min_distance:
                        min_distance = distance
                        nearest = fvg
            
            return nearest
        
        else:
            bearish_fvgs = fvg_data['bearish_fvg']
            if not bearish_fvgs:
                return None
            
            nearest = None
            min_distance = float('inf')
            
            for fvg in bearish_fvgs:
                if fvg['bottom'] > current_price:
                    distance = fvg['bottom'] - current_price
                    if distance < min_distance:
                        min_distance = distance
                        nearest = fvg
            
            return nearest
