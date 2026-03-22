"""
Order module - Defines order types and the Order class for the trading system.

This module handles the creation and tracking of trading orders through their
complete lifecycle from creation to execution.
"""

from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import uuid4


class OrderType(Enum):
    """Enumeration of different order types."""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP = "STOP"
    STOP_LIMIT = "STOP_LIMIT"


class OrderSide(Enum):
    """Enumeration of order sides (buy or sell)."""
    BUY = "BUY"
    SELL = "SELL"


class OrderState(Enum):
    """Enumeration of order states through its lifecycle."""
    PENDING = "PENDING"
    SUBMITTED = "SUBMITTED"
    ACCEPTED = "ACCEPTED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


@dataclass
class Order:
    """
    Represents a trading order with complete lifecycle tracking.
    
    Attributes:
        symbol: The security ticker symbol (e.g., 'AAPL')
        side: OrderSide - whether this is a BUY or SELL order
        quantity: Number of shares to trade
        order_type: OrderType - the type of order (MARKET, LIMIT, etc.)
        price: Limit price (required for LIMIT orders, optional for MARKET)
        stop_price: Stop price (required for STOP and STOP_LIMIT orders)
        order_id: Unique identifier for this order
        timestamp: When the order was created
        state: Current OrderState of this order
        filled_quantity: Number of shares executed so far
        execution_ids: List of execution IDs associated with this order
    """
    symbol: str
    side: OrderSide
    quantity: int
    order_type: OrderType
    price: Optional[float] = None
    stop_price: Optional[float] = None
    order_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    state: OrderState = OrderState.PENDING
    filled_quantity: int = 0
    execution_ids: list = field(default_factory=list)

    def __post_init__(self):
        """Validate order parameters after initialization."""
        self._validate_order()

    def _validate_order(self):
        """
        Validate order parameters are consistent with order type.
        
        Raises:
            ValueError: If order parameters are invalid
        """
        if self.quantity <= 0:
            raise ValueError("Order quantity must be positive")

        if self.order_type == OrderType.LIMIT and self.price is None:
            raise ValueError("LIMIT orders require a price")

        if self.order_type == OrderType.LIMIT and self.price <= 0:
            raise ValueError("LIMIT order price must be positive")

        if self.order_type in (OrderType.STOP, OrderType.STOP_LIMIT):
            if self.stop_price is None:
                raise ValueError(f"{self.order_type.value} orders require a stop price")
            if self.stop_price <= 0:
                raise ValueError("Stop price must be positive")

        if self.order_type == OrderType.STOP_LIMIT and self.price is None:
            raise ValueError("STOP_LIMIT orders require both a price and stop price")

    def add_execution(self, execution_id: str):
        """
        Associate an execution with this order.
        
        Args:
            execution_id: The ID of the execution
        """
        self.execution_ids.append(execution_id)

    def update_filled_quantity(self, quantity: int):
        """
        Update the filled quantity and state accordingly.
        
        Args:
            quantity: Additional quantity that was filled
        """
        self.filled_quantity += quantity

        # Update order state based on fill status
        if self.filled_quantity == 0:
            self.state = OrderState.SUBMITTED
        elif self.filled_quantity < self.quantity:
            self.state = OrderState.PARTIALLY_FILLED
        elif self.filled_quantity == self.quantity:
            self.state = OrderState.FILLED

    def cancel(self):
        """Cancel this order."""
        self.state = OrderState.CANCELLED

    def is_fully_filled(self) -> bool:
        """Check if order is completely filled."""
        return self.filled_quantity == self.quantity

    def is_active(self) -> bool:
        """Check if order is still active (not filled or cancelled)."""
        return self.state in (
            OrderState.PENDING,
            OrderState.SUBMITTED,
            OrderState.ACCEPTED,
            OrderState.PARTIALLY_FILLED,
        )

    def remaining_quantity(self) -> int:
        """Get the unfilled quantity of this order."""
        return self.quantity - self.filled_quantity

    def __repr__(self) -> str:
        return (
            f"Order(id={self.order_id}, {self.side.value} {self.quantity} "
            f"{self.symbol} @ {self.price}, filled={self.filled_quantity}, "
            f"state={self.state.value})"
        )
