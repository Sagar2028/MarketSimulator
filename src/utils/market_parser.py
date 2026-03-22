"""
Market Data Parser module - Utilities for parsing and processing market data.

This module provides parsers for converting raw market data into
market data models that can be used by the trading engine.
"""

import csv
from datetime import datetime
from typing import List, Dict, Optional

from src.models import MarketData, Tick


class MarketDataParser:
    """
    Parser for market data in various formats.
    
    Supports parsing from CSV files and dictionaries.
    """

    @staticmethod
    def parse_csv(filepath: str, symbol: str = None) -> MarketData:
        """
        Parse market data from a CSV file.
        
        Expected CSV columns:
        - timestamp (ISO format)
        - open, high, low, close (OHLC prices)
        - volume
        - bid_price (optional)
        - ask_price (optional)
        - bid_size (optional)
        - ask_size (optional)
        
        Args:
            filepath: Path to CSV file
            symbol: Symbol for the data (required if not in CSV)
            
        Returns:
            MarketData object with parsed ticks
            
        Raises:
            ValueError: If required columns missing or symbol not specified
        """
        ticks = []

        with open(filepath, 'r') as f:
            reader = csv.DictReader(f)

            if not reader.fieldnames:
                raise ValueError("CSV file is empty")

            # Check required columns
            required_cols = {'timestamp', 'open', 'high', 'low', 'close', 'volume'}
            if not required_cols.issubset(set(reader.fieldnames or [])):
                raise ValueError(f"Missing required columns. Need: {required_cols}")

            for row in reader:
                # Parse symbol from row or use provided
                row_symbol = row.get('symbol', symbol)
                if not row_symbol:
                    raise ValueError("Symbol must be in CSV or provided as argument")

                try:
                    tick = MarketDataParser._parse_tick_row(row, row_symbol)
                    ticks.append(tick)
                except (ValueError, KeyError) as e:
                    raise ValueError(f"Error parsing row: {e}")

        if not ticks:
            raise ValueError("No valid ticks found in CSV")

        # Create MarketData and add all ticks
        market_data = MarketData(symbol=ticks[0].symbol)
        for tick in ticks:
            market_data.add_tick(tick)

        return market_data

    @staticmethod
    def parse_dict(data: Dict, symbol: str) -> MarketData:
        """
        Parse market data from a dictionary.
        
        Expected keys:
        - ticks: List of tick dictionaries
        
        Args:
            data: Dictionary with market data
            symbol: Symbol for the data
            
        Returns:
            MarketData object
        """
        market_data = MarketData(symbol=symbol)

        if 'ticks' not in data:
            raise ValueError("Dictionary must contain 'ticks' key")

        for tick_data in data['ticks']:
            tick = MarketDataParser._parse_tick_dict(tick_data, symbol)
            market_data.add_tick(tick)

        return market_data

    @staticmethod
    def _parse_tick_row(row: Dict, symbol: str) -> Tick:
        """
        Parse a single tick from a CSV row.
        
        Args:
            row: Dictionary representing a CSV row
            symbol: Symbol for the tick
            
        Returns:
            Tick object
        """
        timestamp = datetime.fromisoformat(row['timestamp'].strip())
        open_price = float(row['open'])
        high_price = float(row['high'])
        low_price = float(row['low'])
        close_price = float(row['close'])
        volume = int(row.get('volume', 0))

        bid_price = None
        ask_price = None
        bid_size = 0
        ask_size = 0

        if 'bid_price' in row and row['bid_price']:
            bid_price = float(row['bid_price'])
        if 'ask_price' in row and row['ask_price']:
            ask_price = float(row['ask_price'])
        if 'bid_size' in row and row['bid_size']:
            bid_size = int(row['bid_size'])
        if 'ask_size' in row and row['ask_size']:
            ask_size = int(row['ask_size'])

        return Tick(
            symbol=symbol,
            timestamp=timestamp,
            open_price=open_price,
            high_price=high_price,
            low_price=low_price,
            close_price=close_price,
            volume=volume,
            bid_price=bid_price,
            ask_price=ask_price,
            bid_size=bid_size,
            ask_size=ask_size,
        )

    @staticmethod
    def _parse_tick_dict(tick_data: Dict, symbol: str) -> Tick:
        """
        Parse a single tick from a dictionary.
        
        Args:
            tick_data: Dictionary with tick data
            symbol: Symbol for the tick
            
        Returns:
            Tick object
        """
        # Parse timestamp
        if isinstance(tick_data['timestamp'], str):
            timestamp = datetime.fromisoformat(tick_data['timestamp'])
        else:
            timestamp = tick_data['timestamp']

        return Tick(
            symbol=symbol,
            timestamp=timestamp,
            open_price=float(tick_data['open']),
            high_price=float(tick_data['high']),
            low_price=float(tick_data['low']),
            close_price=float(tick_data['close']),
            volume=int(tick_data.get('volume', 0)),
            bid_price=float(tick_data['bid_price']) if 'bid_price' in tick_data else None,
            ask_price=float(tick_data['ask_price']) if 'ask_price' in tick_data else None,
            bid_size=int(tick_data.get('bid_size', 0)),
            ask_size=int(tick_data.get('ask_size', 0)),
        )

    @staticmethod
    def simulate_market_data(
        symbol: str,
        starting_price: float,
        num_ticks: int,
        volatility: float = 0.02,
    ) -> MarketData:
        """
        Generate simulated market data using geometric Brownian motion.
        
        Args:
            symbol: Symbol for the data
            starting_price: Starting price
            num_ticks: Number of ticks to generate
            volatility: Price volatility (daily %)
            
        Returns:
            MarketData with simulated ticks
        """
        import random
        from datetime import timedelta

        market_data = MarketData(symbol=symbol, current_price=starting_price)

        price = starting_price
        timestamp = datetime.utcnow()

        for _ in range(num_ticks):
            # Simulate price movement
            pct_change = random.gauss(0, volatility)
            drift = (1 + pct_change)

            open_p = price
            close_p = price * drift

            # Generate OHLC
            high_p = max(open_p, close_p) * (1 + abs(random.gauss(0, volatility / 2)))
            low_p = min(open_p, close_p) * (1 - abs(random.gauss(0, volatility / 2)))

            volume = random.randint(1000000, 10000000)

            # Generate bid-ask
            bid_p = close_p * (1 - 0.001)  # Typical spread
            ask_p = close_p * (1 + 0.001)

            tick = Tick(
                symbol=symbol,
                timestamp=timestamp,
                open_price=open_p,
                high_price=high_p,
                low_price=low_p,
                close_price=close_p,
                volume=volume,
                bid_price=bid_p,
                ask_price=ask_p,
                bid_size=random.randint(10000, 100000),
                ask_size=random.randint(10000, 100000),
            )

            market_data.add_tick(tick)
            price = close_p
            timestamp += timedelta(hours=1)

        return market_data
