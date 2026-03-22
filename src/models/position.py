"""
Position module - Represents held trading positions.

This module tracks positions acquired through executions and calculates
P&L, average costs, and position metrics.
"""

from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


class PositionType(Enum):
    """Enumeration of position types."""
    LONG = "LONG"
    SHORT = "SHORT"
    FLAT = "FLAT"


@dataclass
class Position:
    """
    Represents a trading position in a security.
    
    A position tracks the accumulation of shares from multiple executions,
    maintaining an average cost basis and calculating unrealized P&L.
    
    Attributes:
        symbol: The security ticker symbol
        position_type: LONG, SHORT, or FLAT
        quantity: Current quantity held (positive for long, negative for short)
        average_cost: Average cost per share
        total_cost: Total cost basis
        current_price: Current market price (for P&L calculation)
        execution_ids: List of execution IDs that created this position
        created_at: When the position was opened
        closed_at: When the position was closed (if applicable)
        realized_pnl: Profit/loss on closed portions
        unrealized_pnl: Profit/loss on open portion
    """
    symbol: str
    quantity: int = 0
    average_cost: float = 0.0
    total_cost: float = 0.0
    current_price: float = 0.0
    execution_ids: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    closed_at: Optional[datetime] = None
    realized_pnl: float = 0.0
    unrealized_pnl: float = 0.0

    @property
    def position_type(self) -> PositionType:
        """Determine position type based on quantity."""
        if self.quantity > 0:
            return PositionType.LONG
        elif self.quantity < 0:
            return PositionType.SHORT
        else:
            return PositionType.FLAT

    def add_execution(self, execution):
        """
        Add an execution to this position, updating cost basis.
        
        Args:
            execution: Execution object to add to position
        """
        if execution.symbol != self.symbol:
            raise ValueError(f"Cannot add execution for {execution.symbol} to {self.symbol} position")

        self.execution_ids.append(execution.execution_id)

        # Get gross proceeds (without commission)
        gross_proceeds = execution.get_gross_proceeds()

        if execution.side.upper() == "BUY":
            # Add to position
            old_quantity = self.quantity
            old_total_cost = self.total_cost

            self.quantity += execution.executed_quantity
            self.total_cost += gross_proceeds + execution.commission

            # Recalculate average cost
            if self.quantity > 0:
                self.average_cost = self.total_cost / self.quantity
        else:  # SELL
            # Reduce position
            if self.quantity > 0:
                # Closing a long position
                proceeds = gross_proceeds - execution.commission
                cost_basis = execution.executed_quantity * self.average_cost
                
                self.realized_pnl += proceeds - cost_basis
                self.quantity -= execution.executed_quantity
                self.total_cost = self.quantity * self.average_cost

                if self.quantity == 0:
                    self.closed_at = execution.timestamp
            else:
                # Opening or adding to a short position
                self.quantity -= execution.executed_quantity
                self.total_cost += gross_proceeds - execution.commission
                self.average_cost = abs(self.total_cost / self.quantity)

    def update_market_price(self, price: float):
        """
        Update current market price and recalculate unrealized P&L.
        
        Args:
            price: New market price
        """
        if price <= 0:
            raise ValueError("Market price must be positive")

        self.current_price = price

        if self.position_type == PositionType.LONG:
            self.unrealized_pnl = self.quantity * (price - self.average_cost)
        elif self.position_type == PositionType.SHORT:
            self.unrealized_pnl = abs(self.quantity) * (self.average_cost - price)
        else:
            self.unrealized_pnl = 0.0

    def get_total_pnl(self) -> float:
        """
        Get total P&L (realized + unrealized).
        
        Returns:
            Total P&L
        """
        return self.realized_pnl + self.unrealized_pnl

    def get_position_value(self) -> float:
        """
        Get current market value of position.
        
        Returns:
            Current market value
        """
        return abs(self.quantity) * self.current_price

    def is_open(self) -> bool:
        """Check if position is open (not flat)."""
        return self.position_type != PositionType.FLAT

    def close(self):
        """Mark position as closed."""
        self.quantity = 0
        self.closed_at = datetime.utcnow()

    def __repr__(self) -> str:
        return (
            f"Position({self.symbol}, qty={self.quantity}, "
            f"avg_cost={self.average_cost:.2f}, current={self.current_price:.2f}, "
            f"unrealized_pnl={self.unrealized_pnl:.2f})"
        )
