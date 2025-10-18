"""
Token Parser
Converts various token formats to standard trading pairs
"""

import re
from typing import Optional

class TokenParser:
    """Parse and normalize token symbols"""
    
    def __init__(self):
        self.common_names = {
            'BITCOIN': 'BTC',
            'ETHEREUM': 'ETH',
            'RIPPLE': 'XRP',
            'CARDANO': 'ADA',
            'SOLANA': 'SOL',
            'POLKADOT': 'DOT',
            'DOGECOIN': 'DOGE',
            'POLYGON': 'MATIC',
            'AVALANCHE': 'AVAX',
            'CHAINLINK': 'LINK'
        }
    
    def parse(self, token_input: str) -> Optional[str]:
        """
        Parse token input and return standard format (e.g. 'BTC/USDT')
        
        Accepts:
        - BTC
        - btc
        - BTC/USDT
        - btc/usdt
        - BITCOIN
        - bitcoin
        
        Returns:
        - BTC/USDT (standard format)
        """
        if not token_input:
            return None
        
        token_input = token_input.strip().upper()
        
        if '/' in token_input:
            parts = token_input.split('/')
            base = parts[0].strip()
            quote = parts[1].strip() if len(parts) > 1 else 'USDT'
            
            base = self.common_names.get(base, base)
            
            return f"{base}/{quote}"
        
        else:
            token = self.common_names.get(token_input, token_input)
            return f"{token}/USDT"
    
    def parse_watchlist(self, watchlist_path: str) -> list:
        """Parse watchlist file and return list of standard symbols"""
        symbols = []
        
        try:
            with open(watchlist_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    
                    if not line or line.startswith('#'):
                        continue
                    
                    symbol = self.parse(line)
                    if symbol and symbol not in symbols:
                        symbols.append(symbol)
            
            return symbols
            
        except FileNotFoundError:
            return []
    
    def is_valid_symbol(self, symbol: str) -> bool:
        """Check if symbol is in valid format"""
        pattern = r'^[A-Z]+/[A-Z]+$'
        return bool(re.match(pattern, symbol))
