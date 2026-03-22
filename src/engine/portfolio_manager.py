"""
Portfolio Manager module - Advanced portfolio analytics and reporting.

This module provides higher-level portfolio analysis, including
risk metrics, performance attribution, and reporting utilities.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass
import math

from src.models import Position, PositionType


@dataclass
class PortfolioMetrics:
    """Portfolio metrics and risk indicators."""
    total_value: float = 0.0
    total_position_value: float = 0.0
    total_cost: float = 0.0
    total_pnl: float = 0.0
    realized_pnl: float = 0.0
    unrealized_pnl: float = 0.0
    gross_exposure: float = 0.0
    net_exposure: float = 0.0
    long_value: float = 0.0
    short_value: float = 0.0
    long_count: int = 0
    short_count: int = 0
    pnl_percent: float = 0.0
    max_drawdown: float = 0.0


class PortfolioManager:
    """
    Manages portfolio analysis and reporting.
    
    Attributes:
        positions: Dictionary of positions indexed by symbol
        metrics_history: Historical metrics for performance tracking
    """

    def __init__(self, positions: Dict[str, Position] = None):
        """
        Initialize the portfolio manager.
        
        Args:
            positions: Dictionary of positions (optional)
        """
        self.positions = positions or {}
        self.metrics_history: List[PortfolioMetrics] = []

    def update_positions(self, positions: Dict[str, Position]):
        """
        Update positions in the portfolio.
        
        Args:
            positions: Dictionary of positions indexed by symbol
        """
        self.positions = positions

    def calculate_metrics(self) -> PortfolioMetrics:
        """
        Calculate comprehensive portfolio metrics.
        
        Returns:
            PortfolioMetrics object with current portfolio state
        """
        metrics = PortfolioMetrics()

        for position in self.positions.values():
            if not position.is_open():
                continue

            position_value = position.get_position_value()
            metrics.total_position_value += position_value
            metrics.total_value += position_value
            metrics.total_cost += position.total_cost
            metrics.realized_pnl += position.realized_pnl
            metrics.unrealized_pnl += position.unrealized_pnl

            if position.position_type == PositionType.LONG:
                metrics.long_value += position_value
                metrics.long_count += 1
                metrics.gross_exposure += position_value
                metrics.net_exposure += position_value
            elif position.position_type == PositionType.SHORT:
                metrics.short_value += position_value
                metrics.short_count += 1
                metrics.gross_exposure += position_value
                metrics.net_exposure -= position_value

        metrics.total_pnl = metrics.realized_pnl + metrics.unrealized_pnl

        # Calculate P&L percentage
        if metrics.total_cost != 0:
            metrics.pnl_percent = (metrics.total_pnl / metrics.total_cost) * 100

        # Store in history
        self.metrics_history.append(metrics)

        return metrics

    def get_position_weights(self) -> Dict[str, float]:
        """
        Get weight of each position relative to total portfolio value.
        
        Returns:
            Dictionary of symbol -> weight (0.0 to 1.0)
        """
        metrics = self.calculate_metrics()
        weights = {}

        if metrics.total_value == 0:
            return weights

        for symbol, position in self.positions.items():
            if position.is_open():
                weight = position.get_position_value() / metrics.total_value
                weights[symbol] = weight

        return weights

    def get_concentration(self) -> Dict[str, float]:
        """
        Get concentration analysis - contribution to portfolio P&L.
        
        Returns:
            Dictionary of symbol -> PnL contribution percentage
        """
        metrics = self.calculate_metrics()
        concentration = {}

        if metrics.total_pnl == 0:
            return concentration

        for symbol, position in self.positions.items():
            if position.is_open():
                position_pnl = position.get_total_pnl()
                contribution = (position_pnl / metrics.total_pnl) * 100
                concentration[symbol] = contribution

        return concentration

    def get_risk_metrics(self) -> Dict[str, float]:
        """
        Calculate risk metrics for the portfolio.
        
        Returns:
            Dictionary with risk indicators
        """
        metrics = self.calculate_metrics()

        # Calculate volatility-related metrics
        position_pnls = [
            pos.unrealized_pnl for pos in self.positions.values() if pos.is_open()
        ]

        # Standard deviation of position P&Ls
        std_dev = self._calculate_std_dev(position_pnls) if position_pnls else 0.0

        # Beta approximation (exposure / market value)
        beta = abs(metrics.net_exposure / metrics.total_value) if metrics.total_value > 0 else 0.0

        return {
            "gross_exposure": metrics.gross_exposure,
            "net_exposure": metrics.net_exposure,
            "position_volatility": std_dev,
            "portfolio_beta": beta,
            "long_short_ratio": (
                metrics.long_value / metrics.short_value
                if metrics.short_value > 0
                else float('inf')
            ),
        }

    def get_top_positions(self, limit: int = 5) -> List[tuple]:
        """
        Get top N positions by value.
        
        Args:
            limit: Number of positions to return
            
        Returns:
            List of (symbol, position) tuples sorted by value
        """
        open_positions = [
            (symbol, pos)
            for symbol, pos in self.positions.items()
            if pos.is_open()
        ]

        sorted_positions = sorted(
            open_positions,
            key=lambda x: x[1].get_position_value(),
            reverse=True,
        )

        return sorted_positions[:limit]

    def get_worst_performers(self, limit: int = 5) -> List[tuple]:
        """
        Get worst performing positions by P&L.
        
        Args:
            limit: Number of positions to return
            
        Returns:
            List of (symbol, position) tuples sorted by P&L (worst first)
        """
        open_positions = [
            (symbol, pos)
            for symbol, pos in self.positions.items()
            if pos.is_open()
        ]

        sorted_positions = sorted(
            open_positions,
            key=lambda x: x[1].get_total_pnl(),
        )

        return sorted_positions[:limit]

    def get_best_performers(self, limit: int = 5) -> List[tuple]:
        """
        Get best performing positions by P&L.
        
        Args:
            limit: Number of positions to return
            
        Returns:
            List of (symbol, position) tuples sorted by P&L (best first)
        """
        open_positions = [
            (symbol, pos)
            for symbol, pos in self.positions.items()
            if pos.is_open()
        ]

        sorted_positions = sorted(
            open_positions,
            key=lambda x: x[1].get_total_pnl(),
            reverse=True,
        )

        return sorted_positions[:limit]

    def generate_report(self) -> str:
        """
        Generate a text report of portfolio state.
        
        Returns:
            Formatted portfolio report
        """
        metrics = self.calculate_metrics()
        risk = self.get_risk_metrics()

        report = []
        report.append("=" * 60)
        report.append("PORTFOLIO REPORT")
        report.append("=" * 60)
        report.append("")

        # Summary metrics
        report.append("PORTFOLIO SUMMARY")
        report.append("-" * 60)
        report.append(f"Total Position Value:     ${metrics.total_value:,.2f}")
        report.append(f"Total Cost Basis:         ${metrics.total_cost:,.2f}")
        report.append(f"Total Realized P&L:       ${metrics.realized_pnl:,.2f}")
        report.append(f"Total Unrealized P&L:     ${metrics.unrealized_pnl:,.2f}")
        report.append(f"Total P&L:                ${metrics.total_pnl:,.2f}")
        report.append(f"P&L %:                    {metrics.pnl_percent:.2f}%")
        report.append("")

        # Exposure metrics
        report.append("EXPOSURE ANALYSIS")
        report.append("-" * 60)
        report.append(f"Long Positions:           {metrics.long_count}")
        report.append(f"Short Positions:          {metrics.short_count}")
        report.append(f"Long Value:               ${metrics.long_value:,.2f}")
        report.append(f"Short Value:              ${metrics.short_value:,.2f}")
        report.append(f"Gross Exposure:           ${risk['gross_exposure']:,.2f}")
        report.append(f"Net Exposure:             ${risk['net_exposure']:,.2f}")
        report.append(f"Long/Short Ratio:         {risk['long_short_ratio']:.2f}")
        report.append("")

        # Risk metrics
        report.append("RISK METRICS")
        report.append("-" * 60)
        report.append(f"Position Volatility:      {risk['position_volatility']:.2f}")
        report.append(f"Portfolio Beta:           {risk['portfolio_beta']:.2f}")
        report.append("")

        # Top positions
        report.append("TOP POSITIONS")
        report.append("-" * 60)
        top_positions = self.get_top_positions(5)
        for symbol, pos in top_positions:
            report.append(
                f"{symbol:8} qty={pos.quantity:6} "
                f"value=${pos.get_position_value():12,.2f} "
                f"pnl=${pos.get_total_pnl():10,.2f}"
            )
        report.append("")

        return "\n".join(report)

    @staticmethod
    def _calculate_std_dev(values: List[float]) -> float:
        """
        Calculate standard deviation.
        
        Args:
            values: List of values
            
        Returns:
            Standard deviation
        """
        if len(values) < 2:
            return 0.0

        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / (len(values) - 1)
        return math.sqrt(variance)
