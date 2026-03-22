# Trading Position Utilities - Visual Guide

## 🏢 System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    TRADING SIMULATOR                         │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              PORTFOLIO MANAGER                       │  │
│  │  • Metrics Calculation                              │  │
│  │  • Risk Analysis                                    │  │
│  │  • Position Weighting                              │  │
│  │  • Report Generation                               │  │
│  └──────────────────────────────────────────────────────┘  │
│                          ↑                                  │
│                          │                                  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │             TRADING ENGINE                          │  │
│  │  • Order Submission                                │  │
│  │  • Execution Simulation                            │  │
│  │  • Position Tracking                               │  │
│  │  • Portfolio Aggregation                           │  │
│  └──────────────────────────────────────────────────────┘  │
│       ↑           ↑            ↑            ↑              │
│       │           │            │            │              │
│   ORDERS      EXECUTIONS   POSITIONS   MARKET DATA         │
│       │           │            │            │              │
│   ┌───▼──────┬────▼───┬────────▼──┬────────▼────┐         │
│   │  Order  │Execution│ Position │ MarketData  │         │
│   │  Models │ Models  │  Models  │   Models    │         │
│   └─────────┴─────────┴──────────┴─────────────┘         │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              UTILITIES                              │  │
│  │  • Market Data Parser                              │  │
│  │  • P&L Calculator                                  │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## 📊 Trade Lifecycle Flow

```
┌─────────────────────────────────────────────────────────────┐
│                 TRADE EXECUTION FLOW                        │
└─────────────────────────────────────────────────────────────┘

1. CREATE ORDER
   ├─ Symbol: "AAPL"
   ├─ Side: BUY
   ├─ Quantity: 100
   ├─ Type: MARKET
   └─ Validation ✓
         │
         ▼
2. SUBMIT ORDER
   ├─ Order State: SUBMITTED
   ├─ Assign Order ID
   ├─ Store in Engine
   └─ Ready for Execution ✓
         │
         ▼
3. EXECUTE ORDER
   ├─ Execution Price: $150.00
   ├─ Execution Quantity: 100
   ├─ Commission: $50.00
   ├─ Create Execution Record
   └─ Order State: FILLED ✓
         │
         ▼
4. UPDATE POSITION
   ├─ Create Position (if new)
   ├─ Calculate Cost Basis: $15,050
   ├─ Update Average Cost: $150.50
   └─ Quantity: 100 ✓
         │
         ▼
5. MARKET UPDATE
   ├─ New Price: $160.00
   ├─ Calculate Unrealized P&L
   ├─ Unrealized P&L: $950.00
   └─ Position Updated ✓
         │
         ▼
6. ANALYZE PORTFOLIO
   ├─ Total Position Value: $16,000
   ├─ Total P&L: $950.00
   ├─ Realized P&L: $0.00
   ├─ Unrealized P&L: $950.00
   └─ Portfolio Ready ✓
```

## 🗂️ File Organization

```
MarketSimulator/
│
├── 📖 Documentation
│   ├── README.md                    # Full documentation
│   ├── QUICKSTART.md               # 5-minute tutorial
│   ├── DEVELOPMENT.md              # Architecture guide
│   └── COMPLETION_SUMMARY.md       # Project summary
│
├── 📦 Source Code
│   └── src/
│       ├── __init__.py             # Package root
│       │
│       ├── models/                 # Data models
│       │   ├── __init__.py
│       │   ├── order.py            # 200 lines
│       │   ├── execution.py        # 150 lines
│       │   ├── position.py         # 250 lines
│       │   └── market_data.py      # 200 lines
│       │
│       ├── engine/                 # Trading engine
│       │   ├── __init__.py
│       │   ├── trading_engine.py   # 350 lines
│       │   └── portfolio_manager.py # 300 lines
│       │
│       └── utils/                  # Utilities
│           ├── __init__.py
│           ├── market_parser.py    # 250 lines
│           └── pnl_calculator.py   # 280 lines
│
├── 🧪 Tests
│   └── tests/
│       └── test_market_simulator.py # 550 lines, 25 tests
│
├── 📝 Configuration
│   ├── setup.py                    # Package setup
│   ├── pyproject.toml              # Project config
│   └── requirements.txt            # Dependencies
│
└── 🚀 Examples
    └── examples.py                 # Example scenario
```

## 📊 Data Model Relationships

```
┌─────────────────────────────────────────────────────────────┐
│                     DATA MODELS                             │
└─────────────────────────────────────────────────────────────┘

Order (1)
├─ order_id: str
├─ symbol: str
├─ side: OrderSide (BUY/SELL)
├─ quantity: int
├─ order_type: OrderType (MARKET/LIMIT/STOP/STOP_LIMIT)
├─ price: Optional[float]
├─ state: OrderState
├─ filled_quantity: int
└─ execution_ids: List[str]  ──────┐
                                   │
                          ┌────────▼────────┐
                          │                 │
                      Execution (*)         │
                      ├─ order_id ◄────────┘
                      ├─ symbol: str
                      ├─ executed_price: float
                      ├─ executed_quantity: int
                      ├─ side: str
                      ├─ commission: float
                      └─ state: ExecutionState
                              │
                              │ (creates)
                              ▼
                        Position (1)
                        ├─ symbol: str
                        ├─ quantity: int
                        ├─ average_cost: float
                        ├─ total_cost: float
                        ├─ current_price: float
                        ├─ realized_pnl: float
                        ├─ unrealized_pnl: float
                        ├─ position_type: PositionType
                        └─ execution_ids: List[str]

MarketData
├─ symbol: str
├─ current_price: float
├─ ticks: List[Tick]
│   └─ Tick
│       ├─ symbol: str
│       ├─ timestamp: datetime
│       ├─ OHLC prices
│       ├─ volume: int
│       ├─ bid_price: float
│       └─ ask_price: float
└─ last_update: datetime
```

## 🔄 Component Interactions

```
                    User Code
                        │
                        ▼
            ┌─────────────────────────┐
            │   TradingEngine         │
            │  ┌─────────────────┐   │
            │  │ submit_order()  │   │
            │  └────────┬────────┘   │
            │           │             │
            │  ┌────────▼────────┐   │
            │  │ execute_order() │   │
            │  └────────┬────────┘   │
            │           │             │
            │  ┌────────▼───────────────────────────┐
            │  │ _update_position() ──→ Position   │
            │  └────────┬───────────────────────────┘
            │           │                            │
            │  ┌────────▼────────┐               Created/Updated
            │  │update_market_   │                    │
            │  │ price()         │                    ▼
            └──┼────────┬────────┼──────────→ Position Updates
               │        │        │            P&L Calculation
               │        │        │
               ▼        ▼        ▼
            Orders  Executions Positions
            │ STORED │ STORED │ STORED │
            │ IN     │ IN     │ IN     │
            │ ENGINE │ ENGINE │ ENGINE │
                         │
                         ▼
            ┌──────────────────────────┐
            │ PortfolioManager         │
            │  ┌──────────────────┐   │
            │  │calculate_metrics()   │
            │  └──────────────────┘   │
            │  ┌──────────────────┐   │
            │  │ get_top_positions()  │
            │  └──────────────────┘   │
            │  ┌──────────────────┐   │
            │  │generate_report() │   │
            │  └──────────────────┘   │
            └──────────┬───────────────┘
                       │
                       ▼
                Reports & Analytics
```

## 🎯 Class Hierarchy

```
Models/
├── OrderType (Enum)
│   ├── MARKET
│   ├── LIMIT
│   ├── STOP
│   └── STOP_LIMIT
├── OrderSide (Enum)
│   ├── BUY
│   └── SELL
├── OrderState (Enum)
│   ├── PENDING
│   ├── SUBMITTED
│   ├── ACCEPTED
│   ├── PARTIALLY_FILLED
│   ├── FILLED
│   ├── CANCELLED
│   └── REJECTED
├── Order (Dataclass)
│   ├── validate()
│   ├── add_execution()
│   ├── update_filled_quantity()
│   └── is_fully_filled()
├── ExecutionState (Enum)
│   ├── PENDING
│   ├── CONFIRMED
│   ├── SETTLED
│   └── REJECTED
├── Execution (Dataclass)
│   ├── get_gross_proceeds()
│   ├── get_net_proceeds()
│   └── state_transitions()
├── PositionType (Enum)
│   ├── LONG
│   ├── SHORT
│   └── FLAT
├── Position (Dataclass)
│   ├── add_execution()
│   ├── update_market_price()
│   ├── get_total_pnl()
│   └── get_position_value()
├── Tick (Dataclass)
│   ├── get_mid_price()
│   └── get_spread()
└── MarketData (Dataclass)
    ├── add_tick()
    ├── get_vwap()
    └── get_price_history()

Engine/
├── TradingEngine
│   ├── submit_order()
│   ├── execute_order()
│   ├── update_market_price()
│   ├── get_portfolio_summary()
│   └── cancel_order()
├── PortfolioMetrics (Dataclass)
│   ├── total_value
│   ├── total_pnl
│   ├── realized_pnl
│   └── unrealized_pnl
└── PortfolioManager
    ├── calculate_metrics()
    ├── get_position_weights()
    ├── get_risk_metrics()
    └── generate_report()

Utils/
├── MarketDataParser
│   ├── parse_csv()
│   ├── parse_dict()
│   └── simulate_market_data()
├── PnLCalculator
│   ├── calculate_average_execution_price()
│   ├── calculate_position_roi()
│   ├── calculate_commission_analysis()
│   ├── calculate_slippage()
│   └── calculate_drawdown()
└── PnLBreakdown (Dataclass)
    ├── gross_pnl
    ├── commissions
    ├── net_pnl
    ├── realized_pnl
    └── unrealized_pnl
```

## 📈 Metrics Calculation Flow

```
Portfolio Positions
    │
    ├─► Position 1 (AAPL)
    │   ├─ Quantity: 100
    │   ├─ Avg Cost: $150.00
    │   ├─ Current: $160.00
    │   ├─ Realized P&L: $0
    │   └─ Unrealized P&L: $1,000
    │
    ├─► Position 2 (MSFT)
    │   ├─ Quantity: 50
    │   ├─ Avg Cost: $300.00
    │   ├─ Current: $290.00
    │   ├─ Realized P&L: $500
    │   └─ Unrealized P&L: -$500
    │
    └─► [Aggregate] ──────────────────────────────────
                    │
                    ▼
            PortfolioManager.calculate_metrics()
                    │
        ┌───────────┼───────────┐
        │           │           │
        ▼           ▼           ▼
    Total Value  Total P&L  Position Weights
    $23,000      $1,000     AAPL: 43.5%
                             MSFT: 56.5%
        │           │           │
        └───────────┼───────────┘
                    │
                    ▼
            Risk Metrics
            ├─ Gross Exposure: $23,000
            ├─ Net Exposure: $23,000
            ├─ Beta: 1.0
            └─ L/S Ratio: ∞
```

## 🔄 Execution & P&L Chain

```
BUY Execution                  SELL Execution
│                              │
├─ Qty: 100                   ├─ Qty: 60
├─ Price: $150.00            ├─ Price: $160.00
├─ Commission: $50           ├─ Commission: $30
│                             │
├─ Gross: $15,000            ├─ Gross: $9,600
├─ Net: -$15,050 (BUY cost)  ├─ Net: $9,570 (SELL proceeds)
│                             │
└─► Add to Position           └─► Reduce Position
    │                             │
    ├─ Qty: 100                   ├─ Qty: 40 (100 - 60)
    ├─ Cost Basis: $15,050        ├─ Realized P&L: $300
    ├─ Avg Cost: $150.50          ├─ New Avg Cost: $150.50
    │                             │
    └─► POSITION: LONG 100        └─► POSITION: LONG 40
        Unrealized P&L: $0            Unrealized P&L: $0
        (Until market price changes)   (From remaining shares)
```

## 🧮 Key Calculations

```
1. Average Cost
   ─────────────
   New Avg Cost = (Old Total Cost + New Purchase Cost) / New Quantity
   
   Example:
   100 @ $150 = $15,000 cost basis
   Add 50 @ $160 = $8,000
   ─────────────────────────
   150 shares = $23,000 / 150 = $153.33 avg cost

2. Realized P&L
   ────────────
   Realized P&L = Sell Price × Qty - (Avg Cost × Qty) - Commission
   
   Example:
   Sell 60 @ $160 = $9,600
   Cost basis: 60 × $153.33 = $9,200
   Commission: $30
   ─────────────────────────
   Realized P&L = $9,600 - $9,200 - $30 = $370

3. Unrealized P&L
   ──────────────
   Unrealized P&L = Current Price × Qty - (Avg Cost × Qty)
   
   Example:
   Remaining 40 @ $160 = $6,400
   Cost basis: 40 × $153.33 = $6,133
   ─────────────────────────
   Unrealized P&L = $6,400 - $6,133 = $267

4. Total P&L
   ─────────
   Total P&L = Realized P&L + Unrealized P&L
             = $370 + $267 = $637
```

---

This visual guide provides a comprehensive overview of the Trading Position Utilities system architecture, data flows, and calculations.
