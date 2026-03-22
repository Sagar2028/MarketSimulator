"""
Market Data module - Handles market pricing information.

This module provides structures for representing market data, including
tick data with OHLC information and bid-ask spreads.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Tick:
    """
    Represents a single market tick with OHLC data.
    
    Attributes:
        symbol: The security ticker symbol
        timestamp: When this tick occurred
        open_price: Opening price
        high_price: Highest price in period
        low_price: Lowest price in period
        close_price: Closing price
        volume: Volume traded
        bid_price: Current bid price
        ask_price: Current ask price
        bid_size: Size available at bid
        ask_size: Size available at ask
    """
    symbol: str
    timestamp: datetime
    open_price: float
    high_price: float
    low_price: float
    close_price: float
    volume: int = 0
    bid_price: Optional[float] = None
    ask_price: Optional[float] = None
    bid_size: int = 0
    ask_size: int = 0

    def __post_init__(self):
        """Validate tick data."""
        if self.open_price <= 0 or self.close_price <= 0:
            raise ValueError("Prices must be positive")
        if self.high_price < self.low_price:
            raise ValueError("High price must be >= low price")
        if self.volume < 0:
            raise ValueError("Volume cannot be negative")

    def get_mid_price(self) -> float:
        """
        Get mid price from bid-ask spread.
        
        Returns:
            Mid price, or close price if bid-ask not available
        """
        if self.bid_price is not None and self.ask_price is not None:
            return (self.bid_price + self.ask_price) / 2
        return self.close_price

    def get_spread(self) -> Optional[float]:
        """
        Get bid-ask spread.
        
        Returns:
            Spread, or None if bid-ask not available
        """
        if self.bid_price is not None and self.ask_price is not None:
            return self.ask_price - self.bid_price
        return None

    def __repr__(self) -> str:
        return (
            f"Tick({self.symbol}, {self.timestamp.isoformat()}, "
            f"O={self.open_price:.2f} H={self.high_price:.2f} "
            f"L={self.low_price:.2f} C={self.close_price:.2f})"
        )


@dataclass
class MarketData:
    """
    Represents aggregated market data for analysis.
    
    Attributes:
        symbol: The security ticker symbol
        current_price: Latest market price
        ticks: List of historical ticks
        last_update: When data was last updated
    """
    symbol: str
    current_price: float = 0.0
    ticks: list = field(default_factory=list)
    last_update: datetime = field(default_factory=datetime.utcnow)

    def add_tick(self, tick: Tick):
        """
        Add a new tick to the market data.
        
        Args:
            tick: Tick to add
        """
        if tick.symbol != self.symbol:
            raise ValueError(f"Cannot add tick for {tick.symbol} to {self.symbol}")
        self.ticks.append(tick)
        self.current_price = tick.close_price
        self.last_update = tick.timestamp

    def get_latest_tick(self) -> Optional[Tick]:
        """Get the most recent tick."""
        return self.ticks[-1] if self.ticks else None

    def get_price_history(self, limit: Optional[int] = None) -> list:
        """
        Get price history.
        
        Args:
            limit: Optional limit on number of ticks to return
            
        Returns:
            List of closing prices
        """
        ticks = self.ticks[-limit:] if limit else self.ticks
        return [tick.close_price for tick in ticks]

    def get_vwap(self, periods: Optional[int] = None) -> float:
        """
        Calculate Volume-Weighted Average Price.
        
        Args:
            periods: Number of periods to include (None for all)
            
        Returns:
            VWAP
        """
        ticks = self.ticks[-periods:] if periods else self.ticks
        if not ticks:
            return 0.0

        total_volume = sum(t.volume for t in ticks)
        if total_volume == 0:
            return sum(t.close_price for t in ticks) / len(ticks)

        vwap = sum(t.close_price * t.volume for t in ticks) / total_volume
        return vwap

    def __repr__(self) -> str:
        return f"MarketData({self.symbol}, price={self.current_price:.2f}, ticks={len(self.ticks)})"
