#!/usr/bin/env python3
"""
Circularity Solver for DCF Models

Handles the debt interest <-> cash flow circularity that exists in integrated
financial models. Uses iterative solving to converge on stable values.

The circularity arises because:
1. Interest expense depends on debt balance
2. Debt balance changes based on cash flow
3. Cash flow depends on interest expense

This module provides iteration logic to solve this circular dependency.
"""

import sys
from dataclasses import dataclass
from typing import Callable


@dataclass
class CircularityConfig:
    """Configuration for circularity solving."""
    max_iterations: int = 100
    tolerance: float = 0.01  # Converge when change < $0.01
    damping_factor: float = 0.5  # Blend old/new values to improve stability


class CircularitySolver:
    """
    Iterative solver for circular references in financial models.

    Example usage:
        solver = CircularitySolver()
        converged, iterations = solver.solve(
            get_interest=lambda: calc_interest(debt_balance),
            get_cash_flow=lambda interest: calc_cash_flow(interest),
            update_debt=lambda cf: update_debt_balance(cf),
            initial_debt=10000
        )
    """

    def __init__(self, config: CircularityConfig = None):
        self.config = config or CircularityConfig()
        self.iteration_history = []

    def solve_interest_cash_flow(
        self,
        opening_debt: float,
        cost_of_debt: float,
        base_cash_flow: float,  # Cash flow before interest
        tax_rate: float,
        min_cash: float = 0,
    ) -> dict:
        """
        Solve the interest <-> cash flow circularity.

        Args:
            opening_debt: Beginning debt balance
            cost_of_debt: Pre-tax cost of debt (annual rate)
            base_cash_flow: Operating cash flow before interest payments
            tax_rate: Corporate tax rate (for interest tax shield)
            min_cash: Minimum cash balance to maintain

        Returns:
            Dictionary with converged values:
            - interest_expense: Annual interest expense
            - cash_flow_after_interest: Cash flow after interest
            - ending_debt: Ending debt balance
            - iterations: Number of iterations to converge
            - converged: Whether solution converged
        """
        debt = opening_debt
        prev_interest = 0
        converged = False

        for iteration in range(self.config.max_iterations):
            # Step 1: Calculate interest on current debt
            interest = debt * cost_of_debt

            # Step 2: Calculate cash flow after interest (with tax shield)
            after_tax_interest = interest * (1 - tax_rate)
            cash_flow_after = base_cash_flow - after_tax_interest

            # Step 3: Determine debt change
            # If positive cash flow, can pay down debt
            # If negative, may need to borrow
            if cash_flow_after > min_cash:
                debt_repayment = min(cash_flow_after - min_cash, debt)
                new_debt = debt - debt_repayment
            else:
                # Need to borrow to maintain min cash
                new_borrowing = min_cash - cash_flow_after
                new_debt = debt + new_borrowing

            # Apply damping to improve convergence
            new_debt = (
                self.config.damping_factor * new_debt +
                (1 - self.config.damping_factor) * debt
            )

            # Record iteration
            self.iteration_history.append({
                'iteration': iteration,
                'debt': debt,
                'interest': interest,
                'cash_flow': cash_flow_after,
            })

            # Check convergence
            if abs(interest - prev_interest) < self.config.tolerance:
                converged = True
                break

            prev_interest = interest
            debt = new_debt

        return {
            'interest_expense': interest,
            'cash_flow_after_interest': cash_flow_after,
            'ending_debt': new_debt,
            'iterations': iteration + 1,
            'converged': converged,
            'history': self.iteration_history,
        }

    def solve_multi_year(
        self,
        years: int,
        opening_debt: float,
        cost_of_debt: float,
        base_cash_flows: list[float],  # One per year
        tax_rate: float,
        min_cash: float = 0,
    ) -> list[dict]:
        """
        Solve circularity across multiple projection years.

        Args:
            years: Number of projection years
            opening_debt: Initial debt balance
            cost_of_debt: Annual interest rate
            base_cash_flows: List of operating cash flows (one per year)
            tax_rate: Corporate tax rate
            min_cash: Minimum cash balance

        Returns:
            List of yearly results with converged values
        """
        results = []
        current_debt = opening_debt

        for year in range(years):
            if year < len(base_cash_flows):
                base_cf = base_cash_flows[year]
            else:
                # Use last available if not enough provided
                base_cf = base_cash_flows[-1] if base_cash_flows else 0

            # Solve for this year
            self.iteration_history = []  # Reset history
            year_result = self.solve_interest_cash_flow(
                opening_debt=current_debt,
                cost_of_debt=cost_of_debt,
                base_cash_flow=base_cf,
                tax_rate=tax_rate,
                min_cash=min_cash,
            )

            year_result['year'] = year + 1
            year_result['opening_debt'] = current_debt
            results.append(year_result)

            # Roll forward debt balance
            current_debt = year_result['ending_debt']

        return results


def solve_model_circularity(
    projections: dict,
    assumptions: dict,
    historical: dict,
) -> dict:
    """
    High-level function to solve circularity in a DCF model.

    This is called by populate_template.py after initial population
    to iterate and converge the circular references.

    Args:
        projections: Dictionary of projection data
        assumptions: Dictionary of model assumptions
        historical: Dictionary of historical data

    Returns:
        Updated projections with converged values
    """
    solver = CircularitySolver()

    # Extract parameters
    cost_of_debt = assumptions.get('cost_of_debt', 0.06)
    tax_rate = assumptions.get('tax_rate', 0.21)
    projection_years = assumptions.get('projection_years', 5)

    # Get opening debt from last historical year
    hist_debt = (
        historical.get('short_term_debt', [0])[-1] +
        historical.get('long_term_debt', [0])[-1]
    )

    # Get base operating cash flows (before interest)
    base_cash_flows = projections.get('operating_cash_flow', [])

    if not base_cash_flows:
        # Calculate from EBITDA - CapEx - Change in NWC
        ebitda = projections.get('ebitda', [])
        capex = projections.get('capex', [])
        delta_nwc = projections.get('change_in_nwc', [])

        base_cash_flows = []
        for i in range(len(ebitda)):
            cf = ebitda[i] if i < len(ebitda) else 0
            cf -= capex[i] if i < len(capex) else 0
            cf -= delta_nwc[i] if i < len(delta_nwc) else 0
            base_cash_flows.append(cf)

    # Solve
    results = solver.solve_multi_year(
        years=projection_years,
        opening_debt=hist_debt,
        cost_of_debt=cost_of_debt,
        base_cash_flows=base_cash_flows,
        tax_rate=tax_rate,
    )

    # Update projections with converged values
    projections['interest_expense'] = [r['interest_expense'] for r in results]
    projections['ending_debt'] = [r['ending_debt'] for r in results]
    projections['circularity_solved'] = True
    projections['circularity_iterations'] = [r['iterations'] for r in results]

    return projections


def print_solution_summary(results: list[dict]):
    """Print a summary of the circularity solution."""
    print("\nCircularity Solution Summary")
    print("=" * 60)
    print(f"{'Year':<6} {'Open Debt':>12} {'Interest':>12} {'End Debt':>12} {'Iters':>6}")
    print("-" * 60)

    for r in results:
        print(
            f"{r['year']:<6} "
            f"{r['opening_debt']:>12,.0f} "
            f"{r['interest_expense']:>12,.0f} "
            f"{r['ending_debt']:>12,.0f} "
            f"{r['iterations']:>6}"
        )

    total_iters = sum(r['iterations'] for r in results)
    all_converged = all(r['converged'] for r in results)

    print("-" * 60)
    print(f"Total iterations: {total_iters}")
    print(f"All converged: {'Yes' if all_converged else 'No - WARNING'}")


def main():
    """Test the circularity solver with sample data."""
    print("Testing Circularity Solver")
    print("=" * 60)

    solver = CircularitySolver()

    # Test parameters
    results = solver.solve_multi_year(
        years=5,
        opening_debt=10000,
        cost_of_debt=0.06,
        base_cash_flows=[2000, 2200, 2400, 2600, 2800],
        tax_rate=0.21,
        min_cash=500,
    )

    print_solution_summary(results)


if __name__ == '__main__':
    main()
