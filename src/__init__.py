"""
MarketSimulator - Trading Position Utilities

A comprehensive Python framework for simulating trading operations,
managing orders, tracking executions, and calculating profit & loss.

Architecture:
- Models: Core data structures (Order, Execution, Position, MarketData)
- Engine: Trading engine and portfolio management
- Utils: Market data parsing and P&L calculations
"""

__version__ = "0.1.0"
__author__ = "Trading Systems Team"

from src.models import (
    Order,
    OrderType,
    OrderState,
    OrderSide,
    Execution,
    ExecutionState,
    Position,
    PositionType,
    MarketData,
    Tick,
)
from src.engine import TradingEngine, PortfolioManager
from src.utils import MarketDataParser, PnLCalculator

__all__ = [
    "Order",
    "OrderType",
    "OrderState",
    "OrderSide",
    "Execution",
    "ExecutionState",
    "Position",
    "PositionType",
    "MarketData",
    "Tick",
    "TradingEngine",
    "PortfolioManager",
    "MarketDataParser",
    "PnLCalculator",
]
