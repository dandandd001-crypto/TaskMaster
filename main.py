"""
Professional Trading Signal System
Main Application Entry Point
"""

import asyncio
import logging
from datetime import datetime
from database import db_manager
from core.market_scanner import MarketScanner
from notifications import TelegramNotifier
from utils import setup_logger
from config import settings

logger = setup_logger()

class TradingSignalSystem:
    """Main trading signal system"""
    
    def __init__(self):
        self.scanner = MarketScanner()
        self.telegram = TelegramNotifier()
        self.running = False
    
    async def initialize(self):
        """Initialize system"""
        logger.info("=== Professional Trading Signal System ===")
        logger.info("Initializing...")
        
        try:
            db_manager.initialize_async()
            await db_manager.create_tables()
            logger.info("✓ Database initialized")
            
            self.scanner.load_tokens()
            logger.info(f"✓ Loaded {len(self.scanner.tokens)} tokens")
            
            await self.telegram.send_startup_message()
            logger.info("✓ Telegram notifications ready")
            
            logger.info("=== System Ready ===")
            logger.info(f"Scan Interval: {settings.SCAN_INTERVAL}s")
            logger.info(f"Batch Size: {settings.BATCH_SIZE} tokens")
            logger.info(f"Timeframes: {', '.join(settings.ALL_TIMEFRAMES)}")
            logger.info(f"Min Confidence: {settings.MIN_CONFIDENCE}/10")
            logger.info(f"Min Risk/Reward: 1:{settings.MIN_RISK_REWARD}")
            logger.info("=" * 40)
            
        except Exception as e:
            logger.error(f"Initialization failed: {e}")
            raise
    
    async def run(self):
        """Run main scanning loop"""
        self.running = True
        
        logger.info("🚀 Starting trading signal system...")
        
        while self.running:
            try:
                scan_start = datetime.utcnow()
                logger.info(f"\n{'='*50}")
                logger.info(f"Scan started: {scan_start.strftime('%Y-%m-%d %H:%M:%S')} UTC")
                logger.info(f"{'='*50}")
                
                result = await self.scanner.scan_all_tokens()
                
                scan_end = datetime.utcnow()
                duration = (scan_end - scan_start).total_seconds()
                
                logger.info(f"\n{'='*50}")
                logger.info(f"Scan complete in {duration:.1f}s")
                logger.info(f"Tokens: {result['tokens_scanned']}")
                logger.info(f"Signals: {result['signals_generated']}")
                logger.info(f"Errors: {result['errors_encountered']}")
                logger.info(f"{'='*50}\n")
                
                await db_manager.log_scan(
                    result['tokens_scanned'],
                    result['signals_generated'],
                    result['errors_encountered'],
                    'success'
                )
                
                logger.info(f"⏳ Waiting {settings.SCAN_INTERVAL}s until next scan...\n")
                await asyncio.sleep(settings.SCAN_INTERVAL)
                
            except KeyboardInterrupt:
                logger.info("Received shutdown signal")
                break
            except Exception as e:
                logger.error(f"Error in scan loop: {e}")
                await self.telegram.send_error_alert(str(e))
                await asyncio.sleep(60)
        
        logger.info("System stopped")
    
    def stop(self):
        """Stop the system"""
        self.running = False

async def main():
    """Main entry point"""
    system = TradingSignalSystem()
    
    try:
        await system.initialize()
        await system.run()
    except KeyboardInterrupt:
        logger.info("\nShutdown requested by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
    finally:
        logger.info("Goodbye!")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nShutdown complete")
