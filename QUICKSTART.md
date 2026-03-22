# Quick Start Guide

Get up and running with the Market Simulator in minutes.

## Installation

```bash
# Navigate to project directory
cd MarketSimulator

# Install dependencies
pip install -r requirements.txt

# Install the package in development mode
pip install -e .
```

## 5-Minute Tutorial

### 1. Create a Trading Engine

```python
from src.engine import TradingEngine
from src.models import Order, OrderType, OrderSide

# Initialize the engine
engine = TradingEngine()
```

### 2. Create and Submit an Order

```python
# Create a market order to buy 100 shares of AAPL
order = Order(
    symbol="AAPL",
    side=OrderSide.BUY,
    quantity=100,
    order_type=OrderType.MARKET,
)

# Submit the order
order_id = engine.submit_order(order)
print(f"Order submitted: {order_id}")
```

### 3. Execute the Order

```python
# Execute the order at $150 per share with $50 commission
execution_id = engine.execute_order(
    order_id,
    execution_price=150.00,
    commission=50.00,
)
print(f"Execution completed: {execution_id}")
```

### 4. Update Market Price

```python
# Price moves to $160
engine.update_market_price("AAPL", 160.00)
```

### 5. Get Portfolio Summary

```python
# Get portfolio snapshot
summary = engine.get_portfolio_summary()

print(f"Position Value: ${summary['total_position_value']:,.2f}")
print(f"Unrealized P&L: ${summary['total_unrealized_pnl']:,.2f}")
print(f"Total P&L: ${summary['total_pnl']:,.2f}")
```

## Common Scenarios

### Limit Orders

```python
# Create a limit order to sell at a specific price
limit_order = Order(
    symbol="AAPL",
    side=OrderSide.SELL,
    quantity=50,
    order_type=OrderType.LIMIT,
    price=160.00,  # Sell at exactly $160
)

order_id = engine.submit_order(limit_order)
engine.execute_order(order_id, execution_price=160.00)
```

### Partial Fills

```python
# Order for 100 shares
order = Order(
    symbol="MSFT",
    side=OrderSide.BUY,
    quantity=100,
    order_type=OrderType.MARKET,
)
order_id = engine.submit_order(order)

# First execution: 60 shares at $300
exec1 = engine.execute_order(order_id, execution_price=300.00, execution_quantity=60)

# Second execution: remaining 40 shares at $301
exec2 = engine.execute_order(order_id, execution_price=301.00, execution_quantity=40)

# Order now fully filled
order = engine.get_order(order_id)
print(f"Status: {order.state.value}")  # Output: FILLED
```

### Multiple Positions

```python
# Buy Apple
apple_order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=100, order_type=OrderType.MARKET)
apple_id = engine.submit_order(apple_order)
engine.execute_order(apple_id, execution_price=150.00)

# Buy Microsoft
msft_order = Order(symbol="MSFT", side=OrderSide.BUY, quantity=50, order_type=OrderType.MARKET)
msft_id = engine.submit_order(msft_order)
engine.execute_order(msft_id, execution_price=300.00)

# Update prices
engine.update_market_price("AAPL", 160.00)
engine.update_market_price("MSFT", 310.00)

# Get all positions
positions = engine.get_all_positions()
for symbol, position in positions.items():
    print(f"{symbol}: {position.quantity} shares, P&L: ${position.get_total_pnl()}")
```

### Portfolio Analysis

```python
from src.engine import PortfolioManager
from src.utils import PnLCalculator

# Create portfolio manager
pm = PortfolioManager(engine.positions)

# Calculate metrics
metrics = pm.calculate_metrics()
print(f"Total Value: ${metrics.total_value:,.2f}")
print(f"Total P&L: ${metrics.total_pnl:,.2f}")
print(f"P&L %: {metrics.pnl_percent:.2f}%")

# Get position weights
weights = pm.get_position_weights()
for symbol, weight in weights.items():
    print(f"{symbol}: {weight*100:.1f}%")

# Risk analysis
risk = pm.get_risk_metrics()
print(f"Net Exposure: ${risk['net_exposure']:,.2f}")
print(f"Beta: {risk['portfolio_beta']:.2f}")

# Generate report
print(pm.generate_report())
```

### Market Data

```python
from src.utils import MarketDataParser
from datetime import datetime

# Simulate market data
market_data = MarketDataParser.simulate_market_data(
    symbol="AAPL",
    starting_price=150.00,
    num_ticks=50,
    volatility=0.02,
)

# Get VWAP
vwap = market_data.get_vwap()
print(f"VWAP: ${vwap:.2f}")

# Get current price
print(f"Current Price: ${market_data.current_price:.2f}")

# Access latest tick
latest = market_data.get_latest_tick()
print(f"Close: ${latest.close_price:.2f}")
```

## Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test
python -m pytest tests/test_market_simulator.py::TestOrder -v

# Run with coverage report
python -m pytest tests/ --cov=src --cov-report=html
```

## Running Examples

```bash
# Run the full example scenario
python examples.py
```

## Project Structure

```
MarketSimulator/
├── src/
│   ├── models/           # Data models
│   ├── engine/           # Trading engine
│   └── utils/            # Utilities
├── tests/                # Test suite
├── examples.py           # Example usage
├── README.md             # Full documentation
├── DEVELOPMENT.md        # Development guide
├── requirements.txt      # Dependencies
├── setup.py             # Package setup
└── QUICKSTART.md        # This file
```

## Key Classes

### TradingEngine
```python
engine = TradingEngine()
engine.submit_order(order)
engine.execute_order(order_id, execution_price)
engine.update_market_price(symbol, price)
engine.get_portfolio_summary()
```

### PortfolioManager
```python
pm = PortfolioManager(positions)
metrics = pm.calculate_metrics()
weights = pm.get_position_weights()
risk = pm.get_risk_metrics()
report = pm.generate_report()
```

### MarketDataParser
```python
data = MarketDataParser.parse_csv(filepath)
data = MarketDataParser.simulate_market_data(...)
data = MarketDataParser.parse_dict(data_dict)
```

### PnLCalculator
```python
vwap = PnLCalculator.calculate_average_execution_price(executions)
roi = PnLCalculator.calculate_position_roi(position)
commission = PnLCalculator.calculate_commission_analysis(executions)
dd, periods = PnLCalculator.calculate_drawdown(pnl_history)
```

## Tips & Tricks

### Print Order Details
```python
order = engine.get_order(order_id)
print(order)  # Automatically formatted
```

### Print Position Summary
```python
position = engine.get_position("AAPL")
print(f"Quantity: {position.quantity}")
print(f"Avg Cost: ${position.average_cost:.2f}")
print(f"Current Price: ${position.current_price:.2f}")
print(f"Unrealized P&L: ${position.unrealized_pnl:,.2f}")
```

### Check Order Status
```python
order = engine.get_order(order_id)
if order.is_fully_filled():
    print("Order completely filled")
elif order.is_active():
    print(f"Partially filled: {order.filled_quantity}/{order.quantity}")
else:
    print(f"Order {order.state.value}")
```

### Quick Portfolio Snapshot
```python
summary = engine.get_portfolio_summary()
print(f"Positions: {summary['open_positions']}")
print(f"P&L: ${summary['total_pnl']:,.2f}")
for pos in summary['positions']:
    print(f"  {pos.symbol}: ${pos.get_position_value():,.2f}")
```

## Next Steps

1. **Read the Full Documentation**: See `README.md` for comprehensive docs
2. **Explore Development Guide**: Check `DEVELOPMENT.md` for architecture details
3. **Run Examples**: Execute `python examples.py` to see full example
4. **Review Tests**: Look at `tests/test_market_simulator.py` for test patterns
5. **Customize**: Start building your own trading strategies!

## Troubleshooting

### Import Errors
```python
# Make sure you're in the project directory and running from correct path
import sys
sys.path.insert(0, '/path/to/MarketSimulator')
```

### Order Not Found
```python
# Check if order_id is correct and order was actually submitted
if order_id in engine.orders:
    print("Order found")
else:
    print("Order not found - check order_id")
```

### Position Not Created
```python
# Positions are only created when executions occur
# Make sure you've called execute_order(), not just submit_order()
engine.execute_order(order_id, execution_price)
position = engine.get_position(symbol)
```

## Getting Help

- Check the docstrings in the source code
- Review the examples in `examples.py`
- Look at test cases in `tests/test_market_simulator.py`
- Read `DEVELOPMENT.md` for architecture details
