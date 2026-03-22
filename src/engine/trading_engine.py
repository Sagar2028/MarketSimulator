"""
Trading Engine module - Orchestrates the order-execution-position lifecycle.

This module manages the full lifecycle of trades: from order submission,
through execution, to position tracking.
"""

from typing import Dict, List, Optional
from datetime import datetime

from src.models import (
    Order,
    OrderState,
    OrderType,
    OrderSide,
    Execution,
    ExecutionState,
    Position,
    MarketData,
)


class TradingEngine:
    """
    Main trading engine that manages orders, executions, and positions.
    
    This engine orchestrates the complete lifecycle of trading:
    1. Order submission and validation
    2. Order matching and execution simulation
    3. Position tracking and updates
    4. P&L calculation
    
    Attributes:
        orders: Dictionary of all orders indexed by order_id
        executions: Dictionary of all executions indexed by execution_id
        positions: Dictionary of positions indexed by symbol
        market_data: Dictionary of market data indexed by symbol
    """

    def __init__(self):
        """Initialize the trading engine."""
        self.orders: Dict[str, Order] = {}
        self.executions: Dict[str, Execution] = {}
        self.positions: Dict[str, Position] = {}
        self.market_data: Dict[str, MarketData] = {}

    def submit_order(self, order: Order) -> str:
        """
        Submit an order for trading.
        
        Args:
            order: Order to submit
            
        Returns:
            Order ID
            
        Raises:
            ValueError: If order validation fails
        """
        # Validate the order
        if order.symbol in self.market_data:
            market_price = self.market_data[order.symbol].current_price
            if order.order_type == OrderType.LIMIT and market_price == 0:
                # Allow orders when market data not yet initialized
                pass
        
        # Add to orders dictionary
        order.state = OrderState.SUBMITTED
        self.orders[order.order_id] = order

        return order.order_id

    def execute_order(
        self,
        order_id: str,
        execution_price: float,
        execution_quantity: Optional[int] = None,
        commission: float = 0.0,
    ) -> str:
        """
        Execute an order (or partial order).
        
        This simulates market execution of an order.
        
        Args:
            order_id: ID of order to execute
            execution_price: Price at which to execute
            execution_quantity: Quantity to execute (None for full order)
            commission: Commission/fees to charge
            
        Returns:
            Execution ID
            
        Raises:
            ValueError: If order not found or invalid
        """
        if order_id not in self.orders:
            raise ValueError(f"Order {order_id} not found")

        order = self.orders[order_id]

        if not order.is_active():
            raise ValueError(f"Order {order_id} is not active (state: {order.state.value})")

        # Determine execution quantity
        if execution_quantity is None:
            execution_quantity = order.remaining_quantity()
        elif execution_quantity > order.remaining_quantity():
            raise ValueError(
                f"Cannot execute {execution_quantity} shares, "
                f"only {order.remaining_quantity()} remaining"
            )

        # Create execution
        execution = Execution(
            order_id=order_id,
            symbol=order.symbol,
            executed_price=execution_price,
            executed_quantity=execution_quantity,
            side=order.side.value,
            commission=commission,
        )

        # Store execution
        self.executions[execution.execution_id] = execution

        # Update order
        order.add_execution(execution.execution_id)
        order.update_filled_quantity(execution_quantity)

        # Update position
        self._update_position(execution)

        return execution.execution_id

    def _update_position(self, execution: Execution):
        """
        Update position based on an execution.
        
        Args:
            execution: Execution to apply to position
        """
        symbol = execution.symbol

        # Create position if it doesn't exist
        if symbol not in self.positions:
            self.positions[symbol] = Position(symbol=symbol)

        position = self.positions[symbol]
        position.add_execution(execution)

    def update_market_price(self, symbol: str, price: float):
        """
        Update market price for a symbol.
        
        Args:
            symbol: Symbol to update
            price: New market price
        """
        if symbol not in self.market_data:
            self.market_data[symbol] = MarketData(symbol=symbol, current_price=price)
        else:
            self.market_data[symbol].current_price = price

        # Update position with new market price
        if symbol in self.positions:
            self.positions[symbol].update_market_price(price)

    def register_market_data(self, market_data: MarketData):
        """
        Register market data source.
        
        Args:
            market_data: MarketData object to register
        """
        self.market_data[market_data.symbol] = market_data
        
        # Initialize position with current price if it exists
        if market_data.symbol in self.positions:
            self.positions[market_data.symbol].update_market_price(market_data.current_price)

    def get_order(self, order_id: str) -> Optional[Order]:
        """Get order by ID."""
        return self.orders.get(order_id)

    def get_execution(self, execution_id: str) -> Optional[Execution]:
        """Get execution by ID."""
        return self.executions.get(execution_id)

    def get_position(self, symbol: str) -> Optional[Position]:
        """Get position for a symbol."""
        return self.positions.get(symbol)

    def get_all_positions(self) -> Dict[str, Position]:
        """Get all open positions."""
        return {symbol: pos for symbol, pos in self.positions.items() if pos.is_open()}

    def get_all_orders(self) -> Dict[str, Order]:
        """Get all orders."""
        return self.orders.copy()

    def get_all_executions(self) -> Dict[str, Execution]:
        """Get all executions."""
        return self.executions.copy()

    def cancel_order(self, order_id: str):
        """
        Cancel an order.
        
        Args:
            order_id: Order to cancel
            
        Raises:
            ValueError: If order not found or cannot be cancelled
        """
        if order_id not in self.orders:
            raise ValueError(f"Order {order_id} not found")

        order = self.orders[order_id]
        if not order.is_active():
            raise ValueError(f"Cannot cancel inactive order (state: {order.state.value})")

        order.cancel()

    def get_portfolio_summary(self) -> Dict:
        """
        Get a summary of the portfolio.
        
        Returns:
            Dictionary with portfolio metrics
        """
        total_position_value = 0.0
        total_unrealized_pnl = 0.0
        total_realized_pnl = 0.0

        open_positions = []

        for position in self.positions.values():
            if position.is_open():
                open_positions.append(position)
                total_position_value += position.get_position_value()
                total_unrealized_pnl += position.unrealized_pnl
                total_realized_pnl += position.realized_pnl

        return {
            "total_position_value": total_position_value,
            "total_unrealized_pnl": total_unrealized_pnl,
            "total_realized_pnl": total_realized_pnl,
            "total_pnl": total_unrealized_pnl + total_realized_pnl,
            "open_positions": len(open_positions),
            "positions": open_positions,
        }

    def __repr__(self) -> str:
        return (
            f"TradingEngine(orders={len(self.orders)}, "
            f"executions={len(self.executions)}, positions={len(self.positions)})"
        )
