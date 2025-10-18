"""
Signal Generator
Generates trading signals with trend-reversal logic
"""

import logging
from typing import Optional
from database import db_manager
from core.signal_scorer import SignalScorer
from core.tp_sl_calculator import TPSLCalculator
from config import settings

logger = logging.getLogger(__name__)

class SignalGenerator:
    """Generate trading signals with deduplication logic"""
    
    def __init__(self):
        self.scorer = SignalScorer()
        self.tp_sl_calc = TPSLCalculator()
    
    async def generate_signal(self, coin: str, df: pd.DataFrame, timeframe: str, 
                               exchange: str = 'MEXC') -> Optional[dict]:
        """
        Generate trading signal for coin
        
        Returns signal dict if valid signal found, None otherwise
        """
        try:
            analysis = self.scorer.analyze_coin(df, timeframe)
            
            if not analysis['signals']:
                return None
            
            for signal in analysis['signals']:
                direction = signal['direction']
                confidence = signal['confidence']
                
                is_allowed = await db_manager.check_signal_allowed(
                    coin, timeframe, direction
                )
                
                if not is_allowed:
                    logger.info(f"Signal blocked: {coin} {direction} {timeframe} (same direction as last signal)")
                    continue
                
                tp_sl_data = self.tp_sl_calc.calculate_tp_sl(
                    df, direction, signal['indicator_data']
                )
                
                if not tp_sl_data['valid']:
                    logger.info(f"Signal invalid: {coin} {direction} {timeframe} (R:R < {settings.MIN_RISK_REWARD})")
                    continue
                
                signal_data = {
                    'coin': coin,
                    'exchange': exchange,
                    'timeframe': timeframe,
                    'direction': direction,
                    'confidence': confidence,
                    'entry_price': tp_sl_data['entry_price'],
                    'entry_zone_low': tp_sl_data['entry_zone_low'],
                    'entry_zone_high': tp_sl_data['entry_zone_high'],
                    'stop_loss': tp_sl_data['stop_loss'],
                    'sl_reason': tp_sl_data['sl_reason'],
                    'risk_percentage': tp_sl_data['risk_percentage'],
                    'tp1': tp_sl_data['tp1'],
                    'tp2': tp_sl_data['tp2'],
                    'tp3': tp_sl_data['tp3'],
                    'risk_reward': tp_sl_data['risk_reward'],
                    'confirmations': '\n'.join(signal['confirmations']),
                    'supertrend_bullish': signal['indicator_data'].get('supertrend', {}).get('trend') == 'bullish',
                    'order_block_detected': bool(signal['indicator_data'].get('order_blocks', {}).get('ob_detected')),
                    'market_structure_bos': bool(signal['indicator_data'].get('market_structure', {}).get('bos_detected')),
                    'liquidity_sweep': bool(signal['indicator_data'].get('liquidity_sweeps', {}).get('sweep_detected')),
                    'fvg_present': bool(signal['indicator_data'].get('fair_value_gaps', {}).get('fvg_detected')),
                    'fib_level': signal['indicator_data'].get('fib_long' if direction == 'LONG' else 'fib_short', {}).get('current_level'),
                    'volume_above_average': signal['indicator_data'].get('volume', {}).get('above_average', False)
                }
                
                await db_manager.save_signal(signal_data)
                
                logger.info(f"Signal generated: {coin} {direction} {timeframe} ({confidence}/10)")
                
                return signal_data
            
            return None
            
        except Exception as e:
            logger.error(f"Error generating signal for {coin}: {e}")
            return None
    
    def get_confidence_label(self, confidence: float) -> str:
        """Get confidence label"""
        if confidence >= 9:
            return "STRONG"
        elif confidence >= 7:
            return "MEDIUM"
        else:
            return "WEAK"
