"""
P&L Calculator module - Advanced profit and loss calculations.

This module provides utilities for calculating various P&L metrics
and performance analytics.
"""

from typing import List, Dict, Tuple
from dataclasses import dataclass

from src.models import Execution, Position


@dataclass
class PnLBreakdown:
    """Detailed P&L breakdown."""
    gross_pnl: float = 0.0  # P&L before commissions
    commissions: float = 0.0  # Total commissions paid
    net_pnl: float = 0.0  # P&L after commissions
    realized_pnl: float = 0.0  # P&L on closed positions
    unrealized_pnl: float = 0.0  # P&L on open positions


class PnLCalculator:
    """
    Advanced P&L calculation utilities.
    
    Provides methods for calculating various P&L metrics including
    realized/unrealized splits, commission analysis, and performance
    metrics.
    """

    @staticmethod
    def calculate_execution_pnl(execution: Execution) -> float:
        """
        Calculate P&L from a single execution.
        
        For a buy execution, this is negative (cost).
        For a sell execution, this is the gross proceeds.
        
        Args:
            execution: Execution to analyze
            
        Returns:
            P&L from this execution
        """
        return execution.get_net_proceeds()

    @staticmethod
    def calculate_position_pnl(position: Position) -> PnLBreakdown:
        """
        Calculate detailed P&L breakdown for a position.
        
        Args:
            position: Position to analyze
            
        Returns:
            PnLBreakdown with detailed metrics
        """
        breakdown = PnLBreakdown()

        # Get execution details to calculate gross vs commission
        gross_pnl = position.realized_pnl + position.unrealized_pnl
        total_cost = position.total_cost

        breakdown.gross_pnl = gross_pnl
        breakdown.realized_pnl = position.realized_pnl
        breakdown.unrealized_pnl = position.unrealized_pnl
        breakdown.net_pnl = position.get_total_pnl()

        return breakdown

    @staticmethod
    def calculate_return_metrics(
        initial_capital: float,
        positions: List[Position],
    ) -> Dict[str, float]:
        """
        Calculate return metrics for portfolio.
        
        Args:
            initial_capital: Starting capital
            positions: List of positions
            
        Returns:
            Dictionary with return metrics
        """
        total_pnl = sum(pos.get_total_pnl() for pos in positions)
        total_unrealized = sum(pos.unrealized_pnl for pos in positions)

        return {
            "total_return": total_pnl / initial_capital if initial_capital > 0 else 0.0,
            "realized_return": (
                total_pnl - total_unrealized
            ) / initial_capital if initial_capital > 0 else 0.0,
            "unrealized_return": total_unrealized / initial_capital if initial_capital > 0 else 0.0,
            "total_pnl": total_pnl,
        }

    @staticmethod
    def calculate_position_roi(position: Position) -> float:
        """
        Calculate return on investment for a position.
        
        ROI = P&L / |Cost Basis|
        
        Args:
            position: Position to analyze
            
        Returns:
            ROI as a decimal (0.05 = 5% return)
        """
        if position.total_cost == 0:
            return 0.0

        return position.get_total_pnl() / abs(position.total_cost)

    @staticmethod
    def calculate_commission_analysis(executions: List[Execution]) -> Dict[str, float]:
        """
        Analyze commissions across executions.
        
        Args:
            executions: List of executions to analyze
            
        Returns:
            Dictionary with commission metrics
        """
        if not executions:
            return {
                "total_commissions": 0.0,
                "avg_commission_per_trade": 0.0,
                "commission_pct_of_volume": 0.0,
            }

        total_commissions = sum(e.commission for e in executions)
        total_volume = sum(e.get_gross_proceeds() for e in executions)
        num_trades = len(executions)

        return {
            "total_commissions": total_commissions,
            "avg_commission_per_trade": total_commissions / num_trades if num_trades > 0 else 0.0,
            "commission_pct_of_volume": (
                total_commissions / total_volume * 100 if total_volume > 0 else 0.0
            ),
        }

    @staticmethod
    def calculate_slippage(
        expected_price: float,
        actual_price: float,
        quantity: int,
    ) -> Tuple[float, float]:
        """
        Calculate slippage from expected execution price.
        
        Args:
            expected_price: Expected price per share
            actual_price: Actual execution price
            quantity: Quantity executed
            
        Returns:
            Tuple of (slippage_amount, slippage_percentage)
        """
        price_difference = actual_price - expected_price
        slippage_amount = price_difference * quantity
        slippage_percentage = (price_difference / expected_price * 100) if expected_price > 0 else 0.0

        return slippage_amount, slippage_percentage

    @staticmethod
    def calculate_average_execution_price(executions: List[Execution], side: str = None) -> float:
        """
        Calculate volume-weighted average execution price.
        
        Args:
            executions: List of executions to analyze
            side: Filter to specific side ('BUY' or 'SELL'), or None for all
            
        Returns:
            VWAP
        """
        if not executions:
            return 0.0

        if side:
            executions = [e for e in executions if e.side.upper() == side.upper()]

        if not executions:
            return 0.0

        total_quantity = sum(e.executed_quantity for e in executions)
        if total_quantity == 0:
            return 0.0

        weighted_sum = sum(
            e.executed_price * e.executed_quantity for e in executions
        )

        return weighted_sum / total_quantity

    @staticmethod
    def calculate_drawdown(pnl_history: List[float]) -> Tuple[float, int]:
        """
        Calculate maximum drawdown in a P&L series.
        
        Args:
            pnl_history: List of P&L values over time
            
        Returns:
            Tuple of (max_drawdown, num_periods_to_recover)
        """
        if not pnl_history:
            return 0.0, 0

        max_pnl = pnl_history[0]
        max_drawdown = 0.0
        periods_to_recover = 0
        in_drawdown = False

        for i, pnl in enumerate(pnl_history):
            if pnl > max_pnl:
                max_pnl = pnl
                in_drawdown = False
                periods_to_recover = 0
            else:
                current_drawdown = max_pnl - pnl
                if current_drawdown > max_drawdown:
                    max_drawdown = current_drawdown
                    in_drawdown = True
                    periods_to_recover = 1
                elif in_drawdown:
                    periods_to_recover += 1

        return max_drawdown, periods_to_recover
