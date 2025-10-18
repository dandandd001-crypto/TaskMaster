"""
Take Profit / Stop Loss Calculator
Calculates optimal entry, SL, and TP levels using multiple methods
"""

import pandas as pd
import numpy as np
from typing import Optional
from indicators import FibonacciRetracement
from config import settings

class TPSLCalculator:
    """Calculate Take Profit and Stop Loss levels"""
    
    def __init__(self):
        self.fib = FibonacciRetracement()
    
    def calculate_tp_sl(self, df: pd.DataFrame, direction: str, 
                         indicator_data: dict) -> dict:
        """
        Calculate complete TP/SL setup
        
        Args:
            df: OHLCV dataframe
            direction: 'LONG' or 'SHORT'
            indicator_data: dict with all indicator results
        
        Returns:
            dict with entry, SL, TP1, TP2, TP3, risk/reward, etc.
        """
        result = {
            'entry_price': None,
            'entry_zone_low': None,
            'entry_zone_high': None,
            'stop_loss': None,
            'sl_reason': None,
            'risk_percentage': None,
            'tp1': None,
            'tp2': None,
            'tp3': None,
            'risk_reward': None,
            'valid': False
        }
        
        if len(df) < 20:
            return result
        
        close = df['close'].values
        current_price = close[-1]
        
        entry_zone = self._calculate_entry_zone(df, direction, indicator_data, current_price)
        result['entry_price'] = entry_zone['entry_price']
        result['entry_zone_low'] = entry_zone['entry_zone_low']
        result['entry_zone_high'] = entry_zone['entry_zone_high']
        
        sl_data = self._calculate_stop_loss(df, direction, indicator_data, entry_zone['entry_price'])
        result['stop_loss'] = sl_data['price']
        result['sl_reason'] = sl_data['reason']
        result['risk_percentage'] = sl_data['risk_percentage']
        
        tp_data = self._calculate_take_profits(df, direction, indicator_data, entry_zone['entry_price'], sl_data['price'])
        result['tp1'] = tp_data['tp1']
        result['tp2'] = tp_data['tp2']
        result['tp3'] = tp_data['tp3']
        result['risk_reward'] = tp_data['risk_reward']
        
        if result['entry_price'] and result['stop_loss'] and result['tp3']:
            if result['risk_reward'] >= settings.MIN_RISK_REWARD:
                result['valid'] = True
        
        return result
    
    def _calculate_entry_zone(self, df: pd.DataFrame, direction: str, 
                               indicator_data: dict, current_price: float) -> dict:
        """Calculate entry zone"""
        entry_zone = {
            'entry_price': current_price,
            'entry_zone_low': current_price * 0.995,
            'entry_zone_high': current_price * 1.005
        }
        
        fib_entry = self.fib.get_entry_zone(df, direction.lower())
        
        if fib_entry['entry_low'] and fib_entry['entry_high']:
            entry_zone['entry_zone_low'] = fib_entry['entry_low']
            entry_zone['entry_zone_high'] = fib_entry['entry_high']
            entry_zone['entry_price'] = (fib_entry['entry_low'] + fib_entry['entry_high']) / 2
        
        ob_data = indicator_data.get('order_blocks', {})
        if direction == 'LONG' and ob_data.get('bullish_ob'):
            ob = ob_data['bullish_ob']
            entry_zone['entry_zone_low'] = ob['zone_low']
            entry_zone['entry_zone_high'] = ob['zone_high']
            entry_zone['entry_price'] = (ob['zone_low'] + ob['zone_high']) / 2
        
        elif direction == 'SHORT' and ob_data.get('bearish_ob'):
            ob = ob_data['bearish_ob']
            entry_zone['entry_zone_low'] = ob['zone_low']
            entry_zone['entry_zone_high'] = ob['zone_high']
            entry_zone['entry_price'] = (ob['zone_low'] + ob['zone_high']) / 2
        
        return entry_zone
    
    def _calculate_stop_loss(self, df: pd.DataFrame, direction: str, 
                              indicator_data: dict, entry_price: float) -> dict:
        """Calculate stop loss level"""
        sl_data = {
            'price': None,
            'reason': 'ATR-based',
            'risk_percentage': 0.0
        }
        
        ob_data = indicator_data.get('order_blocks', {})
        
        if direction == 'LONG':
            if ob_data.get('bullish_ob'):
                ob = ob_data['bullish_ob']
                sl_data['price'] = ob['zone_low'] * 0.998
                sl_data['reason'] = 'Below Order Block'
            
            elif indicator_data.get('liquidity_sweeps', {}).get('bullish_sweep'):
                sweep = indicator_data['liquidity_sweeps']['bullish_sweep']
                sl_data['price'] = sweep['sweep_low'] * 0.998
                sl_data['reason'] = 'Below Liquidity Sweep'
            
            else:
                atr = indicator_data.get('atr', 0)
                if atr > 0:
                    sl_data['price'] = entry_price - (atr * settings.ATR_MULTIPLIER)
                    sl_data['reason'] = f'{settings.ATR_MULTIPLIER}x ATR'
                else:
                    sl_data['price'] = entry_price * 0.98
                    sl_data['reason'] = '2% below entry'
        
        else:
            if ob_data.get('bearish_ob'):
                ob = ob_data['bearish_ob']
                sl_data['price'] = ob['zone_high'] * 1.002
                sl_data['reason'] = 'Above Order Block'
            
            elif indicator_data.get('liquidity_sweeps', {}).get('bearish_sweep'):
                sweep = indicator_data['liquidity_sweeps']['bearish_sweep']
                sl_data['price'] = sweep['sweep_high'] * 1.002
                sl_data['reason'] = 'Above Liquidity Sweep'
            
            else:
                atr = indicator_data.get('atr', 0)
                if atr > 0:
                    sl_data['price'] = entry_price + (atr * settings.ATR_MULTIPLIER)
                    sl_data['reason'] = f'{settings.ATR_MULTIPLIER}x ATR'
                else:
                    sl_data['price'] = entry_price * 1.02
                    sl_data['reason'] = '2% above entry'
        
        if sl_data['price']:
            sl_data['risk_percentage'] = abs(entry_price - sl_data['price']) / entry_price * 100
        
        return sl_data
    
    def _calculate_take_profits(self, df: pd.DataFrame, direction: str, 
                                  indicator_data: dict, entry_price: float, 
                                  stop_loss: float) -> dict:
        """Calculate take profit levels"""
        tp_data = {
            'tp1': None,
            'tp2': None,
            'tp3': None,
            'risk_reward': 0.0
        }
        
        risk = abs(entry_price - stop_loss)
        
        fib_tps = self.fib.get_take_profit_levels(df, direction.lower())
        
        if direction == 'LONG':
            if fib_tps['tp1'] and fib_tps['tp2'] and fib_tps['tp3']:
                tp_data['tp1'] = fib_tps['tp1']
                tp_data['tp2'] = fib_tps['tp2']
                tp_data['tp3'] = fib_tps['tp3']
            else:
                tp_data['tp1'] = entry_price + (risk * 2)
                tp_data['tp2'] = entry_price + (risk * 3)
                tp_data['tp3'] = entry_price + (risk * 5)
        
        else:
            if fib_tps['tp1'] and fib_tps['tp2'] and fib_tps['tp3']:
                tp_data['tp1'] = fib_tps['tp1']
                tp_data['tp2'] = fib_tps['tp2']
                tp_data['tp3'] = fib_tps['tp3']
            else:
                tp_data['tp1'] = entry_price - (risk * 2)
                tp_data['tp2'] = entry_price - (risk * 3)
                tp_data['tp3'] = entry_price - (risk * 5)
        
        if tp_data['tp3']:
            reward = abs(tp_data['tp3'] - entry_price)
            tp_data['risk_reward'] = reward / risk if risk > 0 else 0.0
        
        return tp_data
