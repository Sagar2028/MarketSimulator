"""
Example usage of the MarketSimulator trading system.

This script demonstrates:
1. Creating orders
2. Executing trades
3. Tracking positions
4. Calculating P&L
5. Generating reports
"""

import sys
import os
from datetime import datetime, timedelta

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.models import (
    Order,
    OrderType,
    OrderSide,
    MarketData,
    Tick,
)
from src.engine import TradingEngine, PortfolioManager
from src.utils import MarketDataParser, PnLCalculator


def main():
    """Run example trading scenario."""
    print("=" * 80)
    print("MARKET SIMULATOR - EXAMPLE TRADING SCENARIO")
    print("=" * 80)
    print()

    # Initialize trading engine
    engine = TradingEngine()
    print("✓ Trading engine initialized")
    print()

    # Generate simulated market data
    print("Generating simulated market data...")
    aapl_data = MarketDataParser.simulate_market_data(
        symbol="AAPL",
        starting_price=150.00,
        num_ticks=20,
        volatility=0.02,
    )
    msft_data = MarketDataParser.simulate_market_data(
        symbol="MSFT",
        starting_price=300.00,
        num_ticks=20,
        volatility=0.015,
    )
    print(f"✓ Generated {len(aapl_data.ticks)} AAPL ticks")
    print(f"✓ Generated {len(msft_data.ticks)} MSFT ticks")
    print()

    # Register market data
    engine.register_market_data(aapl_data)
    engine.register_market_data(msft_data)
    print("✓ Market data registered")
    print()

    # Create and execute trades
    print("TRADE EXECUTION LOG")
    print("-" * 80)

    # Trade 1: Buy AAPL
    order1 = Order(
        symbol="AAPL",
        side=OrderSide.BUY,
        quantity=100,
        order_type=OrderType.MARKET,
    )
    order1_id = engine.submit_order(order1)
    exec1_id = engine.execute_order(
        order1_id,
        execution_price=aapl_data.current_price,
        commission=50.00,
    )
    print(f"✓ BUY 100 AAPL @ ${aapl_data.current_price:.2f} (Order: {order1_id[:8]}...)")

    # Trade 2: Buy MSFT
    order2 = Order(
        symbol="MSFT",
        side=OrderSide.BUY,
        quantity=50,
        order_type=OrderType.MARKET,
    )
    order2_id = engine.submit_order(order2)
    exec2_id = engine.execute_order(
        order2_id,
        execution_price=msft_data.current_price,
        commission=50.00,
    )
    print(f"✓ BUY 50 MSFT @ ${msft_data.current_price:.2f} (Order: {order2_id[:8]}...)")

    # Trade 3: Partial sell AAPL
    order3 = Order(
        symbol="AAPL",
        side=OrderSide.SELL,
        quantity=60,
        order_type=OrderType.MARKET,
    )
    order3_id = engine.submit_order(order3)
    new_aapl_price = aapl_data.current_price * 1.05  # Simulate 5% price move
    exec3_id = engine.execute_order(
        order3_id,
        execution_price=new_aapl_price,
        commission=30.00,
    )
    print(f"✓ SELL 60 AAPL @ ${new_aapl_price:.2f} (Order: {order3_id[:8]}...)")

    print()

    # Update market prices to simulate market moves
    print("MARKET PRICE UPDATES")
    print("-" * 80)
    new_aapl_price = aapl_data.current_price * 1.08
    new_msft_price = msft_data.current_price * 0.97

    engine.update_market_price("AAPL", new_aapl_price)
    engine.update_market_price("MSFT", new_msft_price)

    print(f"AAPL: ${aapl_data.current_price:.2f} → ${new_aapl_price:.2f}")
    print(f"MSFT: ${msft_data.current_price:.2f} → ${new_msft_price:.2f}")
    print()

    # Get portfolio summary
    print("PORTFOLIO SUMMARY")
    print("-" * 80)
    summary = engine.get_portfolio_summary()

    print(f"Total Position Value:    ${summary['total_position_value']:,.2f}")
    print(f"Total Unrealized P&L:    ${summary['total_unrealized_pnl']:,.2f}")
    print(f"Total Realized P&L:      ${summary['total_realized_pnl']:,.2f}")
    print(f"Total P&L:               ${summary['total_pnl']:,.2f}")
    print(f"Open Positions:          {summary['open_positions']}")
    print()

    # Detailed position analysis
    print("POSITION DETAILS")
    print("-" * 80)
    for position in summary["positions"]:
        print(f"\n{position.symbol}")
        print(f"  Quantity:              {position.quantity}")
        print(f"  Position Type:         {position.position_type.value}")
        print(f"  Average Cost:          ${position.average_cost:.2f}")
        print(f"  Current Price:         ${position.current_price:.2f}")
        print(f"  Position Value:        ${position.get_position_value():,.2f}")
        print(f"  Realized P&L:          ${position.realized_pnl:,.2f}")
        print(f"  Unrealized P&L:        ${position.unrealized_pnl:,.2f}")
        print(f"  Total P&L:             ${position.get_total_pnl():,.2f}")

    print()

    # Portfolio manager analysis
    print("PORTFOLIO ANALYSIS")
    print("-" * 80)
    pm = PortfolioManager(engine.positions)
    metrics = pm.calculate_metrics()
    weights = pm.get_position_weights()
    risk = pm.get_risk_metrics()

    print(f"Long Positions:          {metrics.long_count}")
    print(f"Short Positions:         {metrics.short_count}")
    print(f"Long Value:              ${metrics.long_value:,.2f}")
    print(f"Short Value:             ${metrics.short_value:,.2f}")
    print(f"Gross Exposure:          ${risk['gross_exposure']:,.2f}")
    print(f"Net Exposure:            ${risk['net_exposure']:,.2f}")
    print()

    print("Position Weights:")
    for symbol, weight in weights.items():
        print(f"  {symbol}: {weight * 100:.1f}%")
    print()

    # Execution analysis
    print("EXECUTION ANALYSIS")
    print("-" * 80)
    all_executions = list(engine.get_all_executions().values())

    avg_price = PnLCalculator.calculate_average_execution_price(all_executions)
    commission_analysis = PnLCalculator.calculate_commission_analysis(all_executions)

    print(f"Total Executions:        {len(all_executions)}")
    print(f"Average Execution Price: ${avg_price:.2f}")
    print(f"Total Commissions:       ${commission_analysis['total_commissions']:,.2f}")
    print(f"Commissions % of Volume: {commission_analysis['commission_pct_of_volume']:.3f}%")
    print()

    print("=" * 80)
    print("SCENARIO COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()
