"""
Telegram Bot for Signal Notifications
"""

import logging
from telegram import Bot
from telegram.error import TelegramError
from config import settings
from datetime import datetime

logger = logging.getLogger(__name__)

class TelegramNotifier:
    """Send trading signals via Telegram"""
    
    def __init__(self):
        self.bot = None
        self.monitor_bot = None
        self.initialize()
    
    def initialize(self):
        """Initialize Telegram bots"""
        try:
            if settings.TELEGRAM_BOT_TOKEN:
                self.bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
                logger.info("Signal Telegram bot initialized")
            
            if settings.TELEGRAM_MONITOR_BOT_TOKEN:
                self.monitor_bot = Bot(token=settings.TELEGRAM_MONITOR_BOT_TOKEN)
                logger.info("Monitor Telegram bot initialized")
                
        except Exception as e:
            logger.error(f"Failed to initialize Telegram bots: {e}")
    
    async def send_signal(self, signal_data: dict):
        """Send trading signal to Telegram"""
        try:
            message = self._format_signal_message(signal_data)
            
            if self.bot and settings.TELEGRAM_CHAT_ID:
                await self.bot.send_message(
                    chat_id=settings.TELEGRAM_CHAT_ID,
                    text=message,
                    parse_mode='HTML'
                )
                logger.info(f"Signal sent to Telegram: {signal_data['coin']} {signal_data['direction']}")
            
        except TelegramError as e:
            logger.error(f"Telegram error: {e}")
        except Exception as e:
            logger.error(f"Error sending signal: {e}")
    
    def _format_signal_message(self, signal: dict) -> str:
        """Format signal as Telegram message"""
        
        confidence_label = self._get_confidence_emoji(signal['confidence'])
        direction_emoji = "🟢" if signal['direction'] == 'LONG' else "🔴"
        
        message = f"{direction_emoji} <b>{confidence_label} {signal['direction']} SIGNAL</b>\n\n"
        message += f"💎 <b>{signal['coin']}</b> | {signal['exchange']}\n"
        message += f"⏰ {datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC\n"
        message += f"📊 Timeframe: <b>{signal['timeframe']}</b>\n"
        message += f"⭐ Confidence: <b>{signal['confidence']}/10</b>\n\n"
        
        message += f"💰 <b>ENTRY ZONE</b>\n"
        if signal.get('entry_zone_low') and signal.get('entry_zone_high'):
            message += f"${signal['entry_zone_low']:.2f} - ${signal['entry_zone_high']:.2f}\n\n"
        else:
            message += f"${signal['entry_price']:.2f}\n\n"
        
        message += f"🛑 <b>STOP LOSS</b>\n"
        message += f"${signal['stop_loss']:.2f}\n"
        message += f"└─ {signal.get('sl_reason', 'Calculated SL')}\n"
        message += f"└─ Risk: {signal.get('risk_percentage', 0):.2f}%\n\n"
        
        message += f"🎯 <b>TAKE PROFIT</b>\n"
        message += f"TP1: ${signal['tp1']:.2f} (Close {settings.TP1_PERCENTAGE}%)\n"
        message += f"TP2: ${signal['tp2']:.2f} (Close {settings.TP2_PERCENTAGE}%)\n"
        message += f"TP3: ${signal['tp3']:.2f} (Close {settings.TP3_PERCENTAGE}%)\n\n"
        
        message += f"📈 Risk/Reward: <b>1:{signal.get('risk_reward', 0):.1f}</b>\n\n"
        
        confirmations = signal.get('confirmations', '').split('\n')
        if confirmations:
            message += f"✅ <b>CONFIRMATIONS ({len(confirmations)}):</b>\n"
            for i, conf in enumerate(confirmations[:9], 1):
                if conf.strip():
                    message += f"{i}. {conf}\n"
        
        return message
    
    def _get_confidence_emoji(self, confidence: float) -> str:
        """Get confidence emoji and label"""
        if confidence >= 9:
            return "🔥 STRONG"
        elif confidence >= 7:
            return "🟡 MEDIUM"
        else:
            return "⚪ WEAK"
    
    async def send_monitor_message(self, message: str):
        """Send system monitoring message"""
        try:
            if self.monitor_bot and settings.TELEGRAM_MONITOR_CHAT_ID:
                await self.monitor_bot.send_message(
                    chat_id=settings.TELEGRAM_MONITOR_CHAT_ID,
                    text=message,
                    parse_mode='HTML'
                )
        except Exception as e:
            logger.error(f"Error sending monitor message: {e}")
    
    async def send_error_alert(self, error_message: str):
        """Send error alert to monitor bot"""
        message = f"⚠️ <b>ERROR ALERT</b>\n\n{error_message}"
        await self.send_monitor_message(message)
    
    async def send_startup_message(self):
        """Send startup notification"""
        message = "✅ <b>Trading Signal System Started</b>\n\n"
        message += f"📊 Monitoring {len(settings.ALL_TIMEFRAMES)} timeframes\n"
        message += f"⚙️ Min Confidence: {settings.MIN_CONFIDENCE}/10\n"
        message += f"🔄 Scan Interval: {settings.SCAN_INTERVAL}s\n"
        await self.send_monitor_message(message)
