# Market Simulator Development Guide

## Project Architecture

This project demonstrates professional software engineering principles applied to a trading system.

### Core Principles

1. **Separation of Concerns**: Each module has a single, well-defined responsibility
2. **Immutability**: Data models are designed to be thread-safe
3. **Extensibility**: Easy to add new order types, position types, etc.
4. **Testability**: Comprehensive test coverage with unit tests
5. **Type Hints**: Full type annotations for clarity and tooling support

## Module Breakdown

### Models (`src/models/`)

#### `order.py`
- **Order**: Central model for representing a trading order
- **OrderType**: Enum for different order types (MARKET, LIMIT, STOP, STOP_LIMIT)
- **OrderSide**: Enum for BUY/SELL direction
- **OrderState**: Enum for order lifecycle states

Key responsibilities:
- Validate order parameters on creation
- Track order state transitions
- Calculate remaining quantity
- Maintain list of associated executions

#### `execution.py`
- **Execution**: Represents when an order (or part of it) is filled
- **ExecutionState**: Enum for execution states

Key responsibilities:
- Calculate gross and net proceeds
- Track commissions
- Manage execution state

#### `position.py`
- **Position**: Represents a holding in a security
- **PositionType**: Enum for LONG/SHORT/FLAT

Key responsibilities:
- Accumulate cost basis from multiple executions
- Calculate average cost
- Split realized vs unrealized P&L
- Calculate position metrics

#### `market_data.py`
- **Tick**: Single market data point with OHLC
- **MarketData**: Time series of ticks

Key responsibilities:
- Store historical price data
- Calculate VWAP
- Provide bid-ask analytics

### Engine (`src/engine/`)

#### `trading_engine.py`
- **TradingEngine**: Central orchestrator

Key responsibilities:
- Order submission and management
- Execution creation and linkage
- Position tracking and updates
- Market price management
- Portfolio summary generation

Workflow:
```
Submit Order → Execute Order → Create Execution → Update Position → Track P&L
```

#### `portfolio_manager.py`
- **PortfolioManager**: Portfolio-level analytics
- **PortfolioMetrics**: Data class for aggregated metrics

Key responsibilities:
- Calculate portfolio-level metrics
- Analyze position weights and concentration
- Calculate risk metrics
- Generate performance reports
- Identify top/worst performers

### Utils (`src/utils/`)

#### `market_parser.py`
- **MarketDataParser**: Parse and simulate market data

Key capabilities:
- Parse from CSV files
- Parse from dictionaries
- Simulate realistic market data using geometric Brownian motion

#### `pnl_calculator.py`
- **PnLCalculator**: Advanced P&L analytics

Key calculations:
- Execution-level P&L
- Position-level P&L breakdown
- Return metrics
- ROI
- Commission analysis
- Slippage analysis
- Drawdown analysis

## Trade Lifecycle

```
1. CREATE ORDER
   Order(symbol="AAPL", quantity=100, ...)
   ↓
2. SUBMIT ORDER
   engine.submit_order(order)
   → Order.state = SUBMITTED
   ↓
3. EXECUTE ORDER
   engine.execute_order(order_id, price=150.00)
   → Create Execution
   → Order.state = PARTIALLY_FILLED or FILLED
   ↓
4. UPDATE POSITION
   Position accumulates execution
   → Update average_cost
   → Update quantity
   ↓
5. MARKET UPDATE
   engine.update_market_price("AAPL", 160.00)
   → Calculate unrealized_pnl
   ↓
6. ANALYZE PORTFOLIO
   engine.get_portfolio_summary()
   → Aggregate all positions
   → Calculate total P&L
```

## Key Design Decisions

### 1. Enum Usage
Enums prevent invalid states by design:
```python
order.state = OrderState.FILLED  # ✓ Valid
order.state = "FILLED"  # ✗ Type error
order.state = "invalid"  # ✗ Doesn't exist
```

### 2. Dataclass Usage
Provides automatic `__init__`, `__repr__`, etc.:
```python
@dataclass
class Order:
    symbol: str
    side: OrderSide
    ...
    
    def __post_init__(self):
        """Validation after __init__"""
        self._validate_order()
```

### 3. Factory Pattern for Parsing
Parser creates objects from various sources:
```python
# From CSV
market_data = MarketDataParser.parse_csv("file.csv")

# Simulated
market_data = MarketDataParser.simulate_market_data(...)
```

### 4. Composition Over Inheritance
- Positions contain executions
- Orders contain execution references
- Portfolio contains positions

## Testing Strategy

### Unit Tests
- Test individual components in isolation
- Mock dependencies
- Cover happy path and error cases

### Test Coverage Areas
1. **Models**: Creation, validation, state transitions
2. **Engine**: Order submission, execution, position updates
3. **Portfolio**: Metrics, weights, risk analysis
4. **Utils**: Parsing, calculations, analysis

### Running Tests
```bash
# All tests
python -m pytest tests/ -v

# Specific file
python -m pytest tests/test_market_simulator.py -v

# Specific class
python -m pytest tests/test_market_simulator.py::TestOrder -v

# With coverage
python -m pytest tests/ --cov=src --cov-report=html
```

## Code Style

### Type Hints
All public functions should have type hints:
```python
def calculate_position_value(position: Position) -> float:
    return position.quantity * position.current_price
```

### Docstrings
Use Google-style docstrings:
```python
def execute_order(self, order_id: str, execution_price: float) -> str:
    """
    Execute an order at specified price.
    
    Args:
        order_id: ID of order to execute
        execution_price: Price per share
        
    Returns:
        Execution ID
        
    Raises:
        ValueError: If order not found
    """
```

### Line Length
Keep lines under 100 characters for readability

## Common Extensions

### Adding a New Order Type

1. Add to `OrderType` enum:
```python
class OrderType(Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    ICEBERG = "ICEBERG"  # New
```

2. Add validation in `Order.__post_init__`:
```python
if self.order_type == OrderType.ICEBERG:
    if self.iceberg_quantity is None:
        raise ValueError("Iceberg orders require iceberg_quantity")
```

### Adding Risk Metrics

```python
def calculate_var(self, confidence_level: float = 0.95) -> float:
    """Calculate Value at Risk"""
    position_pnls = [...]
    # Calculate VaR
    return var_value
```

### Adding Portfolio Reporting

```python
def generate_daily_report(self, date: datetime) -> str:
    """Generate daily performance report"""
    metrics = self.calculate_metrics()
    # Format and return report
```

## Performance Tips

1. **Caching**: Cache frequently accessed metrics
2. **Batch Operations**: Process multiple executions together
3. **Lazy Evaluation**: Calculate metrics only when requested
4. **Efficient Structures**: Use dictionaries for O(1) lookups

## Debugging

### Logging Order Lifecycle
```python
order = engine.get_order(order_id)
print(f"Order state: {order.state}")
print(f"Filled: {order.filled_quantity}/{order.quantity}")
print(f"Executions: {order.execution_ids}")
```

### Analyzing Position
```python
position = engine.get_position("AAPL")
print(f"Cost basis: {position.total_cost}")
print(f"Current value: {position.get_position_value()}")
print(f"Unrealized P&L: {position.unrealized_pnl}")
```

### Portfolio Snapshot
```python
summary = engine.get_portfolio_summary()
for pos in summary["positions"]:
    print(pos)
```

## Future Considerations

### Scalability
- Database persistence for large trade histories
- Event streaming for real-time updates
- Distributed computing for risk calculations

### Advanced Features
- Options Greeks
- Factor-based risk analysis
- Machine learning predictions
- Real-time market connectivity

### Integration
- REST API for external systems
- Database backends (PostgreSQL, MongoDB)
- Message queues (RabbitMQ, Kafka)
- Cloud deployment (AWS, Azure, GCP)
