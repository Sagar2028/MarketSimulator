"""
Comprehensive tests for the MarketSimulator package.
"""

import unittest
from datetime import datetime, timedelta
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.models import (
    Order,
    OrderType,
    OrderSide,
    OrderState,
    Execution,
    ExecutionState,
    Position,
    PositionType,
    MarketData,
    Tick,
)
from src.engine import TradingEngine, PortfolioManager
from src.utils import MarketDataParser, PnLCalculator


class TestOrder(unittest.TestCase):
    """Test Order class."""

    def test_create_market_order(self):
        """Test creating a market order."""
        order = Order(
            symbol="AAPL",
            side=OrderSide.BUY,
            quantity=100,
            order_type=OrderType.MARKET,
        )
        self.assertEqual(order.symbol, "AAPL")
        self.assertEqual(order.quantity, 100)
        self.assertEqual(order.state, OrderState.PENDING)

    def test_create_limit_order(self):
        """Test creating a limit order."""
        order = Order(
            symbol="AAPL",
            side=OrderSide.SELL,
            quantity=50,
            order_type=OrderType.LIMIT,
            price=150.00,
        )
        self.assertEqual(order.price, 150.00)

    def test_invalid_limit_order_without_price(self):
        """Test that limit order requires price."""
        with self.assertRaises(ValueError):
            Order(
                symbol="AAPL",
                side=OrderSide.BUY,
                quantity=100,
                order_type=OrderType.LIMIT,
            )

    def test_order_fill_tracking(self):
        """Test order fill quantity tracking."""
        order = Order(
            symbol="AAPL",
            side=OrderSide.BUY,
            quantity=100,
            order_type=OrderType.MARKET,
        )
        self.assertFalse(order.is_fully_filled())

        order.update_filled_quantity(50)
        self.assertEqual(order.filled_quantity, 50)
        self.assertEqual(order.state, OrderState.PARTIALLY_FILLED)

        order.update_filled_quantity(50)
        self.assertTrue(order.is_fully_filled())
        self.assertEqual(order.state, OrderState.FILLED)

    def test_order_cancellation(self):
        """Test order cancellation."""
        order = Order(
            symbol="AAPL",
            side=OrderSide.BUY,
            quantity=100,
            order_type=OrderType.MARKET,
        )
        order.cancel()
        self.assertEqual(order.state, OrderState.CANCELLED)
        self.assertFalse(order.is_active())


class TestExecution(unittest.TestCase):
    """Test Execution class."""

    def test_create_execution(self):
        """Test creating an execution."""
        execution = Execution(
            order_id="order123",
            symbol="AAPL",
            executed_price=150.00,
            executed_quantity=50,
            side="BUY",
            commission=10.00,
        )
        self.assertEqual(execution.executed_quantity, 50)
        self.assertEqual(execution.commission, 10.00)

    def test_execution_proceeds(self):
        """Test execution P&L calculation."""
        # BUY execution
        buy_exec = Execution(
            order_id="order1",
            symbol="AAPL",
            executed_price=100.00,
            executed_quantity=100,
            side="BUY",
            commission=50.00,
        )
        self.assertEqual(buy_exec.get_gross_proceeds(), 10000.00)
        self.assertEqual(buy_exec.get_net_proceeds(), -10050.00)

        # SELL execution
        sell_exec = Execution(
            order_id="order2",
            symbol="AAPL",
            executed_price=110.00,
            executed_quantity=100,
            side="SELL",
            commission=50.00,
        )
        self.assertEqual(sell_exec.get_gross_proceeds(), 11000.00)
        self.assertEqual(sell_exec.get_net_proceeds(), 10950.00)

    def test_execution_state_transitions(self):
        """Test execution state transitions."""
        execution = Execution(
            order_id="order1",
            symbol="AAPL",
            executed_price=100.00,
            executed_quantity=100,
            side="BUY",
        )
        self.assertEqual(execution.state, ExecutionState.PENDING)

        execution.confirm()
        self.assertEqual(execution.state, ExecutionState.CONFIRMED)

        execution.settle()
        self.assertEqual(execution.state, ExecutionState.SETTLED)


class TestPosition(unittest.TestCase):
    """Test Position class."""

    def test_create_position(self):
        """Test creating a position."""
        position = Position(symbol="AAPL")
        self.assertEqual(position.symbol, "AAPL")
        self.assertEqual(position.position_type, PositionType.FLAT)
        self.assertFalse(position.is_open())

    def test_long_position_from_buy(self):
        """Test building long position from buy executions."""
        position = Position(symbol="AAPL")

        exec1 = Execution(
            order_id="order1",
            symbol="AAPL",
            executed_price=100.00,
            executed_quantity=100,
            side="BUY",
            commission=10.00,
        )
        position.add_execution(exec1)

        self.assertEqual(position.quantity, 100)
        self.assertEqual(position.position_type, PositionType.LONG)
        self.assertEqual(position.average_cost, 100.10)

        # Add more shares
        exec2 = Execution(
            order_id="order2",
            symbol="AAPL",
            executed_price=110.00,
            executed_quantity=50,
            side="BUY",
            commission=5.00,
        )
        position.add_execution(exec2)

        self.assertEqual(position.quantity, 150)
        # Average cost: (10010 + 5505) / 150 = 103.43
        self.assertAlmostEqual(position.average_cost, 103.43, places=1)

    def test_short_position(self):
        """Test building short position."""
        position = Position(symbol="AAPL")

        exec1 = Execution(
            order_id="order1",
            symbol="AAPL",
            executed_price=150.00,
            executed_quantity=100,
            side="SELL",
            commission=10.00,
        )
        position.add_execution(exec1)

        self.assertEqual(position.quantity, -100)
        self.assertEqual(position.position_type, PositionType.SHORT)

    def test_position_pnl_calculation(self):
        """Test position P&L calculation."""
        position = Position(symbol="AAPL")

        # Buy 100 shares at 100
        exec1 = Execution(
            order_id="order1",
            symbol="AAPL",
            executed_price=100.00,
            executed_quantity=100,
            side="BUY",
            commission=0.00,
        )
        position.add_execution(exec1)

        # Update market price to 110
        position.update_market_price(110.00)
        self.assertEqual(position.unrealized_pnl, 1000.00)

        # Sell at 110
        exec2 = Execution(
            order_id="order2",
            symbol="AAPL",
            executed_price=110.00,
            executed_quantity=100,
            side="SELL",
            commission=0.00,
        )
        position.add_execution(exec2)

        self.assertEqual(position.realized_pnl, 1000.00)
        self.assertEqual(position.quantity, 0)


class TestTradingEngine(unittest.TestCase):
    """Test TradingEngine class."""

    def setUp(self):
        """Set up test fixtures."""
        self.engine = TradingEngine()

    def test_submit_order(self):
        """Test submitting an order."""
        order = Order(
            symbol="AAPL",
            side=OrderSide.BUY,
            quantity=100,
            order_type=OrderType.MARKET,
        )
        order_id = self.engine.submit_order(order)

        self.assertIsNotNone(order_id)
        self.assertEqual(self.engine.get_order(order_id).state, OrderState.SUBMITTED)

    def test_execute_order(self):
        """Test executing an order."""
        order = Order(
            symbol="AAPL",
            side=OrderSide.BUY,
            quantity=100,
            order_type=OrderType.MARKET,
        )
        order_id = self.engine.submit_order(order)

        exec_id = self.engine.execute_order(order_id, execution_price=150.00)

        self.assertIsNotNone(exec_id)
        self.assertEqual(self.engine.get_execution(exec_id).executed_quantity, 100)
        self.assertTrue(self.engine.get_order(order_id).is_fully_filled())

    def test_position_tracking(self):
        """Test that positions are tracked correctly."""
        order = Order(
            symbol="AAPL",
            side=OrderSide.BUY,
            quantity=100,
            order_type=OrderType.MARKET,
        )
        order_id = self.engine.submit_order(order)
        self.engine.execute_order(order_id, execution_price=150.00)

        position = self.engine.get_position("AAPL")
        self.assertIsNotNone(position)
        self.assertEqual(position.quantity, 100)
        self.assertEqual(position.average_cost, 150.00)

    def test_market_price_update(self):
        """Test market price updates and unrealized P&L."""
        # Create position
        order = Order(
            symbol="AAPL",
            side=OrderSide.BUY,
            quantity=100,
            order_type=OrderType.MARKET,
        )
        order_id = self.engine.submit_order(order)
        self.engine.execute_order(order_id, execution_price=150.00)

        # Update market price
        self.engine.update_market_price("AAPL", 160.00)

        position = self.engine.get_position("AAPL")
        self.assertEqual(position.unrealized_pnl, 1000.00)

    def test_portfolio_summary(self):
        """Test portfolio summary generation."""
        # Create and execute orders
        order1 = Order(
            symbol="AAPL",
            side=OrderSide.BUY,
            quantity=100,
            order_type=OrderType.MARKET,
        )
        order1_id = self.engine.submit_order(order1)
        self.engine.execute_order(order1_id, execution_price=150.00)

        order2 = Order(
            symbol="MSFT",
            side=OrderSide.BUY,
            quantity=50,
            order_type=OrderType.MARKET,
        )
        order2_id = self.engine.submit_order(order2)
        self.engine.execute_order(order2_id, execution_price=300.00)

        # Update prices
        self.engine.update_market_price("AAPL", 160.00)
        self.engine.update_market_price("MSFT", 310.00)

        summary = self.engine.get_portfolio_summary()
        self.assertEqual(summary["open_positions"], 2)
        self.assertEqual(len(summary["positions"]), 2)


class TestPortfolioManager(unittest.TestCase):
    """Test PortfolioManager class."""

    def test_calculate_metrics(self):
        """Test portfolio metrics calculation."""
        position1 = Position(symbol="AAPL")
        position2 = Position(symbol="MSFT")

        # Add execution to position 1
        exec1 = Execution(
            order_id="order1",
            symbol="AAPL",
            executed_price=100.00,
            executed_quantity=100,
            side="BUY",
        )
        position1.add_execution(exec1)
        position1.update_market_price(110.00)

        # Add execution to position 2
        exec2 = Execution(
            order_id="order2",
            symbol="MSFT",
            executed_price=200.00,
            executed_quantity=50,
            side="BUY",
        )
        position2.add_execution(exec2)
        position2.update_market_price(210.00)

        pm = PortfolioManager({"AAPL": position1, "MSFT": position2})
        metrics = pm.calculate_metrics()

        self.assertEqual(metrics.long_count, 2)
        self.assertEqual(metrics.total_position_value, 21500.00)
        self.assertEqual(metrics.unrealized_pnl, 1500.00)

    def test_get_position_weights(self):
        """Test position weight calculation."""
        position1 = Position(symbol="AAPL")
        position2 = Position(symbol="MSFT")

        exec1 = Execution(
            order_id="order1",
            symbol="AAPL",
            executed_price=100.00,
            executed_quantity=100,
            side="BUY",
        )
        position1.add_execution(exec1)
        position1.update_market_price(100.00)

        exec2 = Execution(
            order_id="order2",
            symbol="MSFT",
            executed_price=200.00,
            executed_quantity=50,
            side="BUY",
        )
        position2.add_execution(exec2)
        position2.update_market_price(200.00)

        pm = PortfolioManager({"AAPL": position1, "MSFT": position2})
        weights = pm.get_position_weights()

        # AAPL: 10000 / 20000 = 0.5
        # MSFT: 10000 / 20000 = 0.5
        self.assertAlmostEqual(weights["AAPL"], 0.5, places=2)
        self.assertAlmostEqual(weights["MSFT"], 0.5, places=2)


class TestPnLCalculator(unittest.TestCase):
    """Test PnLCalculator class."""

    def test_average_execution_price(self):
        """Test VWAP calculation."""
        exec1 = Execution(
            order_id="order1",
            symbol="AAPL",
            executed_price=100.00,
            executed_quantity=100,
            side="BUY",
        )
        exec2 = Execution(
            order_id="order2",
            symbol="AAPL",
            executed_price=110.00,
            executed_quantity=50,
            side="BUY",
        )

        vwap = PnLCalculator.calculate_average_execution_price([exec1, exec2])
        # (100*100 + 110*50) / 150 = 103.33
        self.assertAlmostEqual(vwap, 103.33, places=1)

    def test_commission_analysis(self):
        """Test commission analysis."""
        exec1 = Execution(
            order_id="order1",
            symbol="AAPL",
            executed_price=100.00,
            executed_quantity=100,
            side="BUY",
            commission=10.00,
        )
        exec2 = Execution(
            order_id="order2",
            symbol="AAPL",
            executed_price=110.00,
            executed_quantity=50,
            side="SELL",
            commission=5.00,
        )

        analysis = PnLCalculator.calculate_commission_analysis([exec1, exec2])
        self.assertEqual(analysis["total_commissions"], 15.00)
        self.assertAlmostEqual(analysis["avg_commission_per_trade"], 7.5, places=1)

    def test_slippage_calculation(self):
        """Test slippage calculation."""
        slippage_amount, slippage_pct = PnLCalculator.calculate_slippage(
            expected_price=100.00,
            actual_price=99.90,
            quantity=100,
        )
        self.assertAlmostEqual(slippage_amount, -10.00, places=2)
        self.assertAlmostEqual(slippage_pct, -0.1, places=2)


class TestMarketData(unittest.TestCase):
    """Test MarketData and Tick classes."""

    def test_create_tick(self):
        """Test creating a tick."""
        tick = Tick(
            symbol="AAPL",
            timestamp=datetime.utcnow(),
            open_price=150.00,
            high_price=155.00,
            low_price=149.00,
            close_price=152.00,
            volume=1000000,
        )
        self.assertEqual(tick.symbol, "AAPL")
        self.assertEqual(tick.close_price, 152.00)

    def test_tick_with_bid_ask(self):
        """Test tick with bid-ask spread."""
        tick = Tick(
            symbol="AAPL",
            timestamp=datetime.utcnow(),
            open_price=150.00,
            high_price=155.00,
            low_price=149.00,
            close_price=152.00,
            volume=1000000,
            bid_price=151.99,
            ask_price=152.01,
            bid_size=100000,
            ask_size=100000,
        )
        mid_price = tick.get_mid_price()
        self.assertAlmostEqual(mid_price, 152.00, places=2)

        spread = tick.get_spread()
        self.assertAlmostEqual(spread, 0.02, places=2)

    def test_market_data_vwap(self):
        """Test VWAP calculation."""
        market_data = MarketData(symbol="AAPL")

        tick1 = Tick(
            symbol="AAPL",
            timestamp=datetime.utcnow(),
            open_price=100.00,
            high_price=105.00,
            low_price=99.00,
            close_price=102.00,
            volume=1000000,
        )
        market_data.add_tick(tick1)

        tick2 = Tick(
            symbol="AAPL",
            timestamp=datetime.utcnow() + timedelta(hours=1),
            open_price=102.00,
            high_price=108.00,
            low_price=101.00,
            close_price=105.00,
            volume=1500000,
        )
        market_data.add_tick(tick2)

        vwap = market_data.get_vwap()
        # (102*1000000 + 105*1500000) / 2500000 = 103.8
        self.assertAlmostEqual(vwap, 103.8, places=1)


if __name__ == "__main__":
    unittest.main()
