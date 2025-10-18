"""
Signal Scorer
Combines all indicators and calculates confidence score
"""

import pandas as pd
from typing import List
from config import settings
from indicators import (
    OrderBlocks, FairValueGaps, LiquiditySweeps,
    MarketStructure, SuperTrend, FibonacciRetracement
)

class SignalScorer:
    """Calculate signal confidence score from all indicators"""
    
    def __init__(self):
        self.order_blocks = OrderBlocks()
        self.fair_value_gaps = FairValueGaps()
        self.liquidity_sweeps = LiquiditySweeps()
        self.market_structure = MarketStructure()
        self.supertrend = SuperTrend()
        self.fib = FibonacciRetracement()
    
    def analyze_coin(self, df: pd.DataFrame, timeframe: str) -> dict:
        """
        Analyze coin across all indicators
        
        Returns complete analysis with all indicator results and signals
        """
        result = {
            'timeframe': timeframe,
            'signals': [],
            'indicator_data': {}
        }
        
        if len(df) < 50:
            return result
        
        ob_data = self.order_blocks.detect_order_blocks(df)
        result['indicator_data']['order_blocks'] = ob_data
        
        fvg_data = self.fair_value_gaps.detect_fvg(df)
        result['indicator_data']['fair_value_gaps'] = fvg_data
        
        liquidity_data = self.liquidity_sweeps.detect_liquidity_sweeps(df)
        result['indicator_data']['liquidity_sweeps'] = liquidity_data
        
        liquidity_pools = self.liquidity_sweeps.detect_liquidity_pools(df)
        result['indicator_data']['liquidity_pools'] = liquidity_pools
        
        structure_data = self.market_structure.analyze_market_structure(df)
        result['indicator_data']['market_structure'] = structure_data
        
        supertrend_data = self.supertrend.calculate(df)
        result['indicator_data']['supertrend'] = supertrend_data
        
        atr_value = self.supertrend.get_atr_value(df)
        result['indicator_data']['atr'] = atr_value
        
        fib_data_long = self.fib.calculate_levels(df, 'long')
        fib_data_short = self.fib.calculate_levels(df, 'short')
        result['indicator_data']['fib_long'] = fib_data_long
        result['indicator_data']['fib_short'] = fib_data_short
        
        volume_data = self._analyze_volume(df)
        result['indicator_data']['volume'] = volume_data
        
        long_signal = self._check_long_signal(result['indicator_data'], df)
        if long_signal:
            result['signals'].append(long_signal)
        
        short_signal = self._check_short_signal(result['indicator_data'], df)
        if short_signal:
            result['signals'].append(short_signal)
        
        return result
    
    def _check_long_signal(self, indicator_data: dict, df: pd.DataFrame) -> dict:
        """Check for LONG signal and calculate confidence"""
        score = 0
        confirmations = []
        
        supertrend = indicator_data.get('supertrend', {})
        if supertrend.get('trend') == 'bullish':
            score += settings.WEIGHT_SUPERTREND
            confirmations.append('SuperTrend: Bullish')
        
        ob_data = indicator_data.get('order_blocks', {})
        if ob_data.get('bullish_ob'):
            score += settings.WEIGHT_ORDER_BLOCK
            confirmations.append('Bullish Order Block detected')
        
        structure = indicator_data.get('market_structure', {})
        if structure.get('trend') == 'bullish' or structure.get('choch_type') == 'bullish_choch':
            score += settings.WEIGHT_MARKET_STRUCTURE
            if structure.get('bos_detected'):
                confirmations.append('Market Structure: BOS (bullish)')
            elif structure.get('choch_detected'):
                confirmations.append('Market Structure: CHoCH (bullish reversal)')
        
        liquidity = indicator_data.get('liquidity_sweeps', {})
        if liquidity.get('bullish_sweep'):
            score += settings.WEIGHT_LIQUIDITY_SWEEP
            confirmations.append('Bullish Liquidity Sweep')
        
        fvg = indicator_data.get('fair_value_gaps', {})
        if fvg.get('active_bullish_fvg'):
            score += settings.WEIGHT_FVG
            confirmations.append('Bullish Fair Value Gap present')
        
        volume = indicator_data.get('volume', {})
        if volume.get('above_average'):
            score += settings.WEIGHT_VOLUME
            confirmations.append('Volume above average')
        
        fib_long = indicator_data.get('fib_long', {})
        if fib_long.get('at_fib_level'):
            score += settings.WEIGHT_FIB
            confirmations.append(f"At Fib {fib_long.get('current_level')} level")
        
        max_score = settings.get_max_score()
        confidence = (score / max_score) * 10
        
        if confidence >= settings.MIN_CONFIDENCE:
            return {
                'direction': 'LONG',
                'confidence': round(confidence, 1),
                'score': score,
                'max_score': max_score,
                'confirmations': confirmations,
                'indicator_data': indicator_data
            }
        
        return None
    
    def _check_short_signal(self, indicator_data: dict, df: pd.DataFrame) -> dict:
        """Check for SHORT signal and calculate confidence"""
        score = 0
        confirmations = []
        
        supertrend = indicator_data.get('supertrend', {})
        if supertrend.get('trend') == 'bearish':
            score += settings.WEIGHT_SUPERTREND
            confirmations.append('SuperTrend: Bearish')
        
        ob_data = indicator_data.get('order_blocks', {})
        if ob_data.get('bearish_ob'):
            score += settings.WEIGHT_ORDER_BLOCK
            confirmations.append('Bearish Order Block detected')
        
        structure = indicator_data.get('market_structure', {})
        if structure.get('trend') == 'bearish' or structure.get('choch_type') == 'bearish_choch':
            score += settings.WEIGHT_MARKET_STRUCTURE
            if structure.get('bos_detected'):
                confirmations.append('Market Structure: BOS (bearish)')
            elif structure.get('choch_detected'):
                confirmations.append('Market Structure: CHoCH (bearish reversal)')
        
        liquidity = indicator_data.get('liquidity_sweeps', {})
        if liquidity.get('bearish_sweep'):
            score += settings.WEIGHT_LIQUIDITY_SWEEP
            confirmations.append('Bearish Liquidity Sweep')
        
        fvg = indicator_data.get('fair_value_gaps', {})
        if fvg.get('active_bearish_fvg'):
            score += settings.WEIGHT_FVG
            confirmations.append('Bearish Fair Value Gap present')
        
        volume = indicator_data.get('volume', {})
        if volume.get('above_average'):
            score += settings.WEIGHT_VOLUME
            confirmations.append('Volume above average')
        
        fib_short = indicator_data.get('fib_short', {})
        if fib_short.get('at_fib_level'):
            score += settings.WEIGHT_FIB
            confirmations.append(f"At Fib {fib_short.get('current_level')} level")
        
        max_score = settings.get_max_score()
        confidence = (score / max_score) * 10
        
        if confidence >= settings.MIN_CONFIDENCE:
            return {
                'direction': 'SHORT',
                'confidence': round(confidence, 1),
                'score': score,
                'max_score': max_score,
                'confirmations': confirmations,
                'indicator_data': indicator_data
            }
        
        return None
    
    def _analyze_volume(self, df: pd.DataFrame) -> dict:
        """Analyze volume"""
        if 'volume' not in df.columns or len(df) < 20:
            return {'above_average': False, 'avg_volume': 0}
        
        avg_volume = df['volume'].tail(20).mean()
        current_volume = df['volume'].iloc[-1]
        
        return {
            'above_average': current_volume > avg_volume * 1.2,
            'current_volume': current_volume,
            'avg_volume': avg_volume
        }
