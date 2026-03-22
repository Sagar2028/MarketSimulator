"""
Execution module - Represents the actual execution of trades.

This module models the fulfillment of orders when they are matched
in the market.
"""

from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import uuid4


class ExecutionState(Enum):
    """Enumeration of execution states."""
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    SETTLED = "SETTLED"
    REJECTED = "REJECTED"


@dataclass
class Execution:
    """
    Represents the execution of an order (or portion of it).
    
    Attributes:
        order_id: Reference to the order being executed
        symbol: The security ticker symbol
        executed_price: Price at which shares were executed
        executed_quantity: Number of shares executed
        side: BUY or SELL
        execution_id: Unique identifier for this execution
        timestamp: When the execution occurred
        state: Current ExecutionState
        commission: Trading commission/fees
        notes: Additional execution details
    """
    order_id: str
    symbol: str
    executed_price: float
    executed_quantity: int
    side: str  # "BUY" or "SELL"
    execution_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    state: ExecutionState = ExecutionState.PENDING
    commission: float = 0.0
    notes: Optional[str] = None

    def __post_init__(self):
        """Validate execution parameters."""
        if self.executed_quantity <= 0:
            raise ValueError("Executed quantity must be positive")
        if self.executed_price <= 0:
            raise ValueError("Executed price must be positive")
        if self.commission < 0:
            raise ValueError("Commission cannot be negative")

    def get_gross_proceeds(self) -> float:
        """
        Calculate gross proceeds (before commission).
        
        Returns:
            Gross value of the execution
        """
        return self.executed_price * self.executed_quantity

    def get_net_proceeds(self) -> float:
        """
        Calculate net proceeds (after commission).
        
        Returns:
            Net value of the execution after subtracting commission
        """
        gross = self.get_gross_proceeds()
        if self.side.upper() == "BUY":
            return -gross - self.commission
        else:  # SELL
            return gross - self.commission

    def confirm(self):
        """Confirm this execution."""
        self.state = ExecutionState.CONFIRMED

    def settle(self):
        """Settle this execution."""
        self.state = ExecutionState.SETTLED

    def reject(self):
        """Reject this execution."""
        self.state = ExecutionState.REJECTED

    def __repr__(self) -> str:
        return (
            f"Execution(id={self.execution_id}, {self.side} {self.executed_quantity} "
            f"{self.symbol} @ {self.executed_price}, order={self.order_id})"
        )
