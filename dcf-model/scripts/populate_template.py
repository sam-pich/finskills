#!/usr/bin/env python3
"""
Populate DCF Template

Copy the pre-formatted DCF template and populate with company-specific data.
This script implements the copy-and-populate workflow for consistent Excel output.
"""

import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Literal

try:
    from openpyxl import load_workbook
    from openpyxl.utils import get_column_letter
except ImportError:
    print("Error: openpyxl is required. Install with: pip install openpyxl")
    sys.exit(1)


def load_json_file(path: str) -> dict:
    """Load and parse a JSON file."""
    with open(path, 'r') as f:
        return json.load(f)


def load_template(template_path: str):
    """Load the Excel template workbook."""
    return load_workbook(template_path)


def populate_cover_tab(ws, company_name: str, ticker: str, dcf_type: str):
    """Populate the Cover tab with company identification."""
    ws['B4'] = company_name
    ws['B5'] = ticker
    ws['B8'] = f"{dcf_type} FCF Analysis"
    ws['B10'] = datetime.now().strftime('%B %d, %Y')


def populate_assumptions_tab(ws, assumptions: dict, market_data: dict):
    """Populate the Assumptions tab with model inputs."""
    mapping = {
        # Model config
        'dcf_type': 'C4',
        'complexity': 'C5',
        'projection_years': 'C6',
        'terminal_method': 'C7',
        'historical_years': 'C8',
        # Cost assumptions
        'gross_margin_target': 'C28',
        'rd_pct': 'C29',
        'sga_pct': 'C30',
        'other_opex_pct': 'C31',
        # Working capital
        'dso': 'C43',
        'dio': 'C44',
        'dpo': 'C45',
        # CapEx
        'capex_pct': 'C53',
        'da_pct': 'C54',
        # Capital structure
        'risk_free_rate': 'C61',
        'equity_risk_premium': 'C62',
        'beta': 'C63',
        'target_de': 'C66',
        'cost_of_debt': 'C67',
        'tax_rate': 'C68',
        # Terminal value
        'terminal_growth': 'C78',
        'exit_multiple': 'C79',
        # Other
        'shares_outstanding': 'C86',
        'current_price': 'C87',
    }

    for key, cell in mapping.items():
        if key in assumptions:
            ws[cell] = assumptions[key]

    # Market data section
    market_mapping = {
        '52w_high': 'C93',
        '52w_low': 'C94',
        'beta': 'C95',
        'market_cap': 'C96',
        'pt_low': 'C98',
        'pt_consensus': 'C99',
        'pt_high': 'C100',
    }

    for key, cell in market_mapping.items():
        if key in market_data:
            ws[cell] = market_data[key]


def populate_historical_tab(ws, historical_data: dict, start_col: str = 'C', years: int = 5):
    """Populate the Historical tab with EDGAR financial data."""
    # Row mapping for historical data
    row_mapping = {
        'revenue': 4,
        'cost_of_revenue': 6,
        'rd_expense': 10,
        'sga_expense': 11,
        'interest_expense': 15,
        'income_tax': 17,
        'net_income': 19,
        # Balance sheet
        'cash': 28,
        'accounts_receivable': 29,
        'inventory': 30,
        'ppe_net': 33,
        'total_assets': 37,
        'accounts_payable': 39,
        'short_term_debt': 40,
        'long_term_debt': 45,
        'total_liabilities': 47,
        'total_equity': 48,
        # Cash flow
        'da': 59,
        'capex': 65,
        'cfo': 63,
    }

    start_col_num = ord(start_col) - ord('A') + 1

    for field, row in row_mapping.items():
        if field in historical_data:
            values = historical_data[field]
            for i, value in enumerate(values[:years]):
                col = get_column_letter(start_col_num + i)
                ws[f'{col}{row}'] = value


def populate_projections_tab(ws, projections: dict, start_col: str = 'C', years: int = 5):
    """Populate projection driver cells (formulas handle the rest)."""
    # Revenue growth rates for projection years
    if 'revenue_growth' in projections:
        start_col_num = ord(start_col) - ord('A') + 1
        for i, rate in enumerate(projections['revenue_growth'][:years]):
            col = get_column_letter(start_col_num + i)
            ws[f'{col}5'] = rate  # Row 5 = growth rate row


def configure_display(wb, dcf_type: str, historical_years: int, projection_years: int):
    """Configure display settings: hide unused columns, set DCF type visibility."""
    # Hide unused historical columns (max 10, columns C-L)
    historical_ws = wb['Historical']
    for i in range(historical_years, 10):
        col = get_column_letter(3 + i)  # C=3, so C+i
        historical_ws.column_dimensions[col].hidden = True

    # Hide unused projection columns (max 15, columns C-Q)
    projections_ws = wb['Projections']
    for i in range(projection_years, 15):
        col = get_column_letter(3 + i)
        projections_ws.column_dimensions[col].hidden = True

    # Configure DCF Valuation tab visibility
    dcf_ws = wb['DCF Valuation']
    if dcf_type == 'Unlevered':
        # Hide Levered FCF section (rows 50-70 typically)
        for row in range(50, 71):
            dcf_ws.row_dimensions[row].hidden = True
    else:
        # Hide Unlevered FCF section (rows 3-45 typically)
        for row in range(3, 46):
            dcf_ws.row_dimensions[row].hidden = True


def set_config_cells(wb, dcf_type: str, historical_years: int, projection_years: int):
    """Set hidden config cells that control conditional formulas."""
    # Check if Config sheet exists, create if not
    if 'Config' not in wb.sheetnames:
        wb.create_sheet('Config')
        wb['Config'].sheet_state = 'hidden'

    config_ws = wb['Config']
    config_ws['A1'] = dcf_type
    config_ws['A2'] = historical_years
    config_ws['A3'] = projection_years


def populate_dcf_template(
    template_path: str,
    output_path: str,
    dcf_type: Literal["Unlevered", "Levered"],
    historical_years: int,
    projection_years: int,
    historical_data: dict,
    assumptions: dict,
    market_data: dict,
    projections: dict = None,
) -> None:
    """
    Copy template and populate with company-specific data.

    Args:
        template_path: Path to dcf_template.xlsx
        output_path: Output path for populated workbook
        dcf_type: "Unlevered" or "Levered"
        historical_years: Number of historical years (3-10)
        projection_years: Number of projection years (3-15)
        historical_data: Dict with EDGAR financial data
        assumptions: Dict with model assumptions
        market_data: Dict with current market data
        projections: Optional dict with projection drivers
    """
    # Copy template to output
    shutil.copy(template_path, output_path)

    # Load the copied workbook
    wb = load_workbook(output_path)

    # Extract company info from assumptions
    company_name = assumptions.get('company_name', 'Company')
    ticker = assumptions.get('ticker', 'TICK')

    # Populate each tab
    populate_cover_tab(wb['Cover'], company_name, ticker, dcf_type)
    populate_assumptions_tab(wb['Assumptions'], assumptions, market_data)
    populate_historical_tab(wb['Historical'], historical_data, years=historical_years)

    if projections:
        populate_projections_tab(wb['Projections'], projections, years=projection_years)

    # Configure display
    configure_display(wb, dcf_type, historical_years, projection_years)
    set_config_cells(wb, dcf_type, historical_years, projection_years)

    # Save
    wb.save(output_path)
    print(f"Populated DCF model saved to: {output_path}")


def generate_test_data() -> tuple[dict, dict, dict, dict]:
    """Generate sample data for testing template population."""
    historical_data = {
        'revenue': [50000, 55000, 60000, 65000, 70000],
        'cost_of_revenue': [30000, 32000, 35000, 38000, 40000],
        'rd_expense': [5000, 5500, 6000, 6500, 7000],
        'sga_expense': [8000, 8500, 9000, 9500, 10000],
        'net_income': [5000, 6000, 7000, 8000, 9000],
        'cash': [10000, 12000, 14000, 16000, 18000],
        'accounts_receivable': [8000, 9000, 10000, 11000, 12000],
        'ppe_net': [20000, 22000, 24000, 26000, 28000],
        'total_assets': [60000, 65000, 70000, 75000, 80000],
        'total_liabilities': [25000, 27000, 29000, 31000, 33000],
        'total_equity': [35000, 38000, 41000, 44000, 47000],
        'da': [3000, 3200, 3400, 3600, 3800],
        'capex': [4000, 4200, 4400, 4600, 4800],
    }

    assumptions = {
        'company_name': 'Test Corporation',
        'ticker': 'TEST',
        'dcf_type': 'Unlevered',
        'complexity': '2-stage',
        'projection_years': 5,
        'terminal_method': 'Perpetuity',
        'historical_years': 5,
        'gross_margin_target': 0.42,
        'rd_pct': 0.10,
        'sga_pct': 0.14,
        'capex_pct': 0.07,
        'risk_free_rate': 0.045,
        'equity_risk_premium': 0.055,
        'beta': 1.1,
        'target_de': 0.3,
        'cost_of_debt': 0.06,
        'tax_rate': 0.21,
        'terminal_growth': 0.025,
        'shares_outstanding': 500,
        'current_price': 140.00,
    }

    market_data = {
        '52w_high': 160.00,
        '52w_low': 110.00,
        'beta': 1.1,
        'market_cap': 70000,
        'pt_low': 130.00,
        'pt_consensus': 155.00,
        'pt_high': 180.00,
    }

    projections = {
        'revenue_growth': [0.08, 0.07, 0.06, 0.05, 0.04],
    }

    return historical_data, assumptions, market_data, projections


def main():
    parser = argparse.ArgumentParser(
        description='Populate DCF template with company data'
    )
    parser.add_argument('--template', required=True, help='Path to dcf_template.xlsx')
    parser.add_argument('--output', required=True, help='Output path for populated workbook')
    parser.add_argument('--dcf-type', choices=['Unlevered', 'Levered'], default='Unlevered')
    parser.add_argument('--historical', type=int, default=5, help='Historical years (3-10)')
    parser.add_argument('--projections', type=int, default=5, help='Projection years (3-15)')
    parser.add_argument('--data', help='Path to parsed financials JSON')
    parser.add_argument('--assumptions', help='Path to assumptions JSON')
    parser.add_argument('--market', help='Path to market data JSON')
    parser.add_argument('--test-mode', action='store_true', help='Use test data')

    args = parser.parse_args()

    # Validate inputs
    if not (3 <= args.historical <= 10):
        print("Error: Historical years must be between 3 and 10")
        sys.exit(1)
    if not (3 <= args.projections <= 15):
        print("Error: Projection years must be between 3 and 15")
        sys.exit(1)

    if args.test_mode:
        historical_data, assumptions, market_data, projections = generate_test_data()
    else:
        if not all([args.data, args.assumptions, args.market]):
            print("Error: --data, --assumptions, and --market are required (or use --test-mode)")
            sys.exit(1)

        historical_data = load_json_file(args.data)
        assumptions = load_json_file(args.assumptions)
        market_data = load_json_file(args.market)
        projections = {}

    # Create output directory if needed
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    populate_dcf_template(
        template_path=args.template,
        output_path=str(output_path),
        dcf_type=args.dcf_type,
        historical_years=args.historical,
        projection_years=args.projections,
        historical_data=historical_data,
        assumptions=assumptions,
        market_data=market_data,
        projections=projections,
    )


if __name__ == '__main__':
    main()
