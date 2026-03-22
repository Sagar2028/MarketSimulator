# Market Simulator - Trading Position Utilities

A comprehensive Python framework for simulating trading operations, managing orders, tracking executions, and calculating profit & loss.

## Overview

This project implements a full trading simulation system with the following components:

### Architecture

```
MarketSimulator/
├── src/
│   ├── models/          # Core data models
│   │   ├── order.py     # Order, OrderType, OrderState, OrderSide
│   │   ├── execution.py # Execution, ExecutionState
│   │   ├── position.py  # Position, PositionType
│   │   └── market_data.py # MarketData, Tick
│   ├── engine/          # Trading engine
│   │   ├── trading_engine.py # Order-Execution-Position orchestration
│   │   └── portfolio_manager.py # Portfolio analytics
│   └── utils/           # Utilities
│       ├── market_parser.py # Market data parsing
│       └── pnl_calculator.py # P&L calculations
├── tests/               # Test suite
└── examples.py          # Example usage
```

## Key Features

### 1. **Order Management**
- Support for multiple order types (MARKET, LIMIT, STOP, STOP_LIMIT)
- Full order lifecycle tracking (PENDING → SUBMITTED → FILLED)
- Partial order fills with quantity tracking
- Order cancellation support

### 2. **Execution Tracking**
- Execution creation with price and quantity
- Commission and slippage tracking
- Gross vs net proceeds calculation
- Execution state management

### 3. **Position Management**
- Long and short position support
- Average cost basis calculation
- Realized and unrealized P&L tracking
- Multi-execution position accumulation

### 4. **Market Data**
- OHLC tick data support
- Bid-ask spread tracking
- Volume-Weighted Average Price (VWAP) calculation
- Market price updates

### 5. **Trading Engine**
- Order submission and validation
- Order execution simulation
- Position tracking and updates
- Portfolio summary generation
- Multi-symbol support

### 6. **Portfolio Management**
- Comprehensive portfolio metrics
- Position weighting analysis
- Risk metrics (gross/net exposure, beta)
- Top/worst performer tracking
- Performance reporting

### 7. **P&L Analytics**
- Realized vs unrealized P&L split
- Execution average price (VWAP)
- Commission analysis
- Slippage calculation
- Return metrics
- Drawdown analysis

## Data Models

### Order
```python
Order(
    symbol="AAPL",
    side=OrderSide.BUY,
    quantity=100,
    order_type=OrderType.MARKET,
    price=None,  # Required for LIMIT orders
    stop_price=None,  # Required for STOP orders
)
```

### Execution
```python
Execution(
    order_id="order123",
    symbol="AAPL",
    executed_price=150.00,
    executed_quantity=100,
    side="BUY",
    commission=50.00,
)
```

### Position
```python
Position(
    symbol="AAPL",
    quantity=100,
    average_cost=150.10,
    current_price=160.00,
)
```

### MarketData
```python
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
)

market_data = MarketData(symbol="AAPL")
market_data.add_tick(tick)
```

## Usage Examples

### Basic Trading Scenario

```python
from src.models import Order, OrderType, OrderSide
from src.engine import TradingEngine

# Initialize engine
engine = TradingEngine()

# Create and submit order
order = Order(
    symbol="AAPL",
    side=OrderSide.BUY,
    quantity=100,
    order_type=OrderType.MARKET,
)
order_id = engine.submit_order(order)

# Execute order
exec_id = engine.execute_order(
    order_id,
    execution_price=150.00,
    commission=50.00,
)

# Update market price
engine.update_market_price("AAPL", 160.00)

# Get portfolio summary
summary = engine.get_portfolio_summary()
print(f"Total P&L: ${summary['total_pnl']:,.2f}")
```

### Market Data Parsing

```python
from src.utils import MarketDataParser

# Simulate market data
market_data = MarketDataParser.simulate_market_data(
    symbol="AAPL",
    starting_price=150.00,
    num_ticks=100,
    volatility=0.02,
)

# Parse from CSV
market_data = MarketDataParser.parse_csv(
    filepath="market_data.csv",
    symbol="AAPL",
)
```

### Portfolio Analysis

```python
from src.engine import PortfolioManager

pm = PortfolioManager(engine.positions)
metrics = pm.calculate_metrics()
weights = pm.get_position_weights()
risk_metrics = pm.get_risk_metrics()
report = pm.generate_report()
```

### P&L Calculations

```python
from src.utils import PnLCalculator

# Average execution price
vwap = PnLCalculator.calculate_average_execution_price(executions)

# Commission analysis
analysis = PnLCalculator.calculate_commission_analysis(executions)

# Slippage
slippage_amt, slippage_pct = PnLCalculator.calculate_slippage(
    expected_price=150.00,
    actual_price=149.90,
    quantity=100,
)

# Return metrics
returns = PnLCalculator.calculate_return_metrics(
    initial_capital=100000.00,
    positions=positions,
)
```

## Running Tests

```bash
# Run all tests
python -m pytest tests/test_market_simulator.py -v

# Run specific test class
python -m pytest tests/test_market_simulator.py::TestOrder -v

# Run with coverage
python -m pytest tests/test_market_simulator.py --cov=src
```

## Running Examples

```bash
python examples.py
```

## Key Design Patterns

### 1. **Object-Oriented Design**
- Clean separation of concerns
- Each model has a single responsibility
- Encapsulation of business logic

### 2. **State Management**
- Enums for order and execution states
- State transitions tracked explicitly
- Immutable enums prevent invalid states

### 3. **Factory Pattern**
- MarketDataParser for market data creation
- TradingEngine as central orchestrator

### 4. **Composition**
- Positions composed of executions
- Orders linked to executions
- Portfolio composed of positions

### 5. **Validation**
- Input validation in `__post_init__`
- Type hints throughout
- Defensive programming

## Performance Considerations

1. **Position Tracking**: O(1) lookups by symbol
2. **Execution Processing**: O(1) per execution
3. **Portfolio Metrics**: O(n) where n = number of positions
4. **P&L Calculations**: O(m) where m = number of executions

## Future Enhancements

1. **Order Types**
   - Iceberg orders
   - Time-weighted orders
   - Algorithmic order types

2. **Market Impact**
   - Realistic price impact modeling
   - Order flow analysis
   - Market depth simulation

3. **Risk Management**
   - Value at Risk (VaR) calculation
   - Greeks for options
   - Correlation analysis

4. **Reporting**
   - Performance attribution
   - Factor analysis
   - Risk dashboards

5. **Persistence**
   - Database integration
   - Trade history storage
   - Performance analytics

## File Structure

```
MarketSimulator/
├── src/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── order.py
│   │   ├── execution.py
│   │   ├── position.py
│   │   └── market_data.py
│   ├── engine/
│   │   ├── __init__.py
│   │   ├── trading_engine.py
│   │   └── portfolio_manager.py
│   └── utils/
│       ├── __init__.py
│       ├── market_parser.py
│       └── pnl_calculator.py
├── tests/
│   └── test_market_simulator.py
├── examples.py
├── README.md
├── requirements.txt
└── setup.py
```

## Dependencies

- Python 3.8+
- No external dependencies (uses standard library only)

## License

MIT License

## Contact

For questions or contributions, please open an issue or pull request.
