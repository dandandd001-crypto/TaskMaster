"""
Logging Configuration
"""

import logging
import sys
from config import settings

def setup_logger():
    """Setup application logging"""
    
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('trading_signals.log')
        ]
    )
    
    logger = logging.getLogger('trading_pro')
    logger.setLevel(log_level)
    
    return logger
