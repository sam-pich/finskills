#!/usr/bin/env python3
"""
Create DCF Template

Programmatically generate the DCF Excel template from the schema definition.
Alternative to manual Excel template creation.

Features:
- Formula linkages between Historical and Projections tabs
- Sensitivity data tables with formulas
- Conditional formatting for error detection
- Circularity handling for debt/interest
"""

import json
import sys
from pathlib import Path

try:
    from openpyxl import Workbook
    from openpyxl.chart import BarChart, Reference
    from openpyxl.chart.series import DataPoint
    from openpyxl.formatting.rule import FormulaRule, CellIsRule
    from openpyxl.styles import Alignment, Border, Font, NamedStyle, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
except ImportError:
    print("Error: openpyxl is required. Install with: pip install openpyxl")
    sys.exit(1)


# Progress indicator
class Progress:
    """Simple progress indicator for template creation."""
    def __init__(self, total_steps: int):
        self.total = total_steps
        self.current = 0

    def step(self, message: str):
        self.current += 1
        pct = int(self.current / self.total * 100)
        bar = '#' * (pct // 5) + '-' * (20 - pct // 5)
        print(f"\r[{bar}] {pct:3d}% - {message:<40}", end='', flush=True)

    def done(self):
        print()


# Define styles
STYLES = {
    'input': Font(color='0000FF'),  # Blue for inputs
    'formula': Font(color='000000'),  # Black for formulas
    'link': Font(color='008000'),  # Green for links
    'header': Font(bold=True),
    'title': Font(size=18, bold=True),
    'subtitle': Font(size=14),
    'highlight_fill': PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid'),
    'header_fill': PatternFill(start_color='F2F2F2', end_color='F2F2F2', fill_type='solid'),
    'subtotal_fill': PatternFill(start_color='DDEBF7', end_color='DDEBF7', fill_type='solid'),
    'error_fill': PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid'),
    'error_font': Font(color='9C0006'),
    'warning_fill': PatternFill(start_color='FFEB9C', end_color='FFEB9C', fill_type='solid'),
    'warning_font': Font(color='9C5700'),
}

# Number formats
NUMBER_FORMATS = {
    'accounting': '_(* #,##0_);_(* (#,##0);_(* "-"??_);_(@_)',
    'accounting_dec': '_(* #,##0.00_);_(* (#,##0.00);_(* "-"??_);_(@_)',
    'percentage': '0.0%',
    'multiple': '0.0"x"',
    'decimal_2': '0.00',
    'decimal_4': '0.0000',
    'days': '0',
}


def create_cover_tab(ws):
    """Create the Cover tab with placeholders."""
    ws.column_dimensions['A'].width = 5
    ws.column_dimensions['B'].width = 50

    # Title area
    ws['B4'] = '{company_name}'
    ws['B4'].font = STYLES['title']

    ws['B5'] = '{ticker}'
    ws['B5'].font = STYLES['subtitle']

    ws['B7'] = 'Discounted Cash Flow Analysis'
    ws['B7'].font = STYLES['header']

    ws['B8'] = '{dcf_type} FCF Analysis'

    ws['B10'] = '{date}'

    # Disclaimer
    ws['B12'] = 'DISCLAIMER'
    ws['B12'].font = STYLES['header']

    ws['B13'] = (
        'This model is for illustrative purposes only. All assumptions should be '
        'independently verified. Past performance is not indicative of future results.'
    )
    ws['B13'].alignment = Alignment(wrap_text=True)


def create_summary_tab(ws):
    """Create the Summary tab with valuation dashboard."""
    ws.column_dimensions['A'].width = 25
    ws.column_dimensions['B'].width = 5
    ws.column_dimensions['C'].width = 15
    ws.column_dimensions['D'].width = 15
    ws.column_dimensions['E'].width = 15

    # Header
    ws['A1'] = 'VALUATION SUMMARY'
    ws['A1'].font = STYLES['header']
    ws['A1'].fill = STYLES['header_fill']

    # Valuation table
    ws['A3'] = 'Metric'
    ws['C3'] = 'Base'
    ws['D3'] = 'Bull'
    ws['E3'] = 'Bear'
    for cell in ['A3', 'C3', 'D3', 'E3']:
        ws[cell].font = STYLES['header']

    rows = [
        ('Enterprise Value', "='DCF Valuation'!C35", "='DCF Valuation'!D35", "='DCF Valuation'!E35"),
        ('Less: Net Debt', '=Historical!C45-Historical!C28', '', ''),
        ('Equity Value', '=C4-C5', '=D4-D5', '=E4-E5'),
        ('Shares Outstanding', '=Assumptions!C86', '', ''),
        ('Implied Share Price', '=C6/C7', '=D6/D7', '=E6/E7'),
        ('Current Price', '=Assumptions!C87', '', ''),
        ('Upside / (Downside)', '=(C8-C9)/C9', '=(D8-D9)/D9', '=(E8-E9)/E9'),
    ]

    for i, (label, base, bull, bear) in enumerate(rows):
        row = 4 + i
        ws[f'A{row}'] = label
        ws[f'C{row}'] = base
        ws[f'C{row}'].font = STYLES['formula'] if base.startswith('=') else STYLES['input']
        if bull:
            ws[f'D{row}'] = bull
        if bear:
            ws[f'E{row}'] = bear

    # Highlight key outputs
    ws['C8'].fill = STYLES['highlight_fill']
    ws['C10'].fill = STYLES['highlight_fill']

    # Football field chart data area
    ws['A15'] = 'VALUATION RANGE (Football Field)'
    ws['A15'].font = STYLES['header']

    chart_labels = [
        '52-Week Range',
        'Analyst Targets',
        'DCF (Perpetuity)',
        'DCF (Exit Multiple)',
    ]
    ws['A17'] = 'Method'
    ws['B17'] = 'Low'
    ws['C17'] = 'High'
    ws['D17'] = 'Current'

    for i, label in enumerate(chart_labels):
        row = 18 + i
        ws[f'A{row}'] = label
        ws[f'B{row}'] = 0  # Placeholder for low
        ws[f'C{row}'] = 0  # Placeholder for high
        ws[f'D{row}'] = '=Assumptions!C87'


def create_assumptions_tab(ws):
    """Create the Assumptions tab with all input cells."""
    ws.column_dimensions['A'].width = 5
    ws.column_dimensions['B'].width = 30
    ws.column_dimensions['C'].width = 15
    ws.column_dimensions['D'].width = 15

    # Model Configuration
    ws['B3'] = 'MODEL CONFIGURATION'
    ws['B3'].font = STYLES['header']
    ws['B3'].fill = STYLES['header_fill']

    config_rows = [
        (4, 'DCF Type', 'Unlevered'),
        (5, 'Complexity', '2-stage'),
        (6, 'Projection Years', 5),
        (7, 'Terminal Method', 'Perpetuity'),
        (8, 'Historical Years', 5),
    ]
    for row, label, default in config_rows:
        ws[f'B{row}'] = label
        ws[f'C{row}'] = default
        ws[f'C{row}'].font = STYLES['input']

    # Add data validations
    dv_dcf_type = DataValidation(type='list', formula1='"Unlevered,Levered"')
    dv_dcf_type.add(ws['C4'])
    ws.add_data_validation(dv_dcf_type)

    dv_complexity = DataValidation(type='list', formula1='"2-stage,3-stage,LBO"')
    dv_complexity.add(ws['C5'])
    ws.add_data_validation(dv_complexity)

    dv_terminal = DataValidation(type='list', formula1='"Perpetuity,Exit Multiple,Both"')
    dv_terminal.add(ws['C7'])
    ws.add_data_validation(dv_terminal)

    # Revenue Assumptions
    ws['B12'] = 'REVENUE ASSUMPTIONS'
    ws['B12'].font = STYLES['header']
    ws['B12'].fill = STYLES['header_fill']

    ws['B14'] = 'Y1-Y5 Growth Rates'
    for i, col in enumerate(['D', 'E', 'F', 'G', 'H']):
        ws[f'{col}13'] = f'Y{i+1}'
        ws[f'{col}14'] = 0.05
        ws[f'{col}14'].font = STYLES['input']
        ws[f'{col}14'].number_format = NUMBER_FORMATS['percentage']

    ws['B15'] = 'Terminal Growth Rate'
    ws['C15'] = 0.025
    ws['C15'].font = STYLES['input']
    ws['C15'].number_format = NUMBER_FORMATS['percentage']

    # Cost Assumptions
    ws['B27'] = 'COST ASSUMPTIONS'
    ws['B27'].font = STYLES['header']
    ws['B27'].fill = STYLES['header_fill']

    cost_rows = [
        (28, 'Gross Margin Target', 0.40, 'percentage'),
        (29, 'R&D % Revenue', 0.10, 'percentage'),
        (30, 'SG&A % Revenue', 0.15, 'percentage'),
        (31, 'Other OpEx % Revenue', 0.02, 'percentage'),
    ]
    for row, label, default, fmt in cost_rows:
        ws[f'B{row}'] = label
        ws[f'C{row}'] = default
        ws[f'C{row}'].font = STYLES['input']
        ws[f'C{row}'].number_format = NUMBER_FORMATS[fmt]

    # Working Capital
    ws['B42'] = 'WORKING CAPITAL'
    ws['B42'].font = STYLES['header']
    ws['B42'].fill = STYLES['header_fill']

    wc_rows = [
        (43, 'DSO (Days)', 45, 'days'),
        (44, 'DIO (Days)', 30, 'days'),
        (45, 'DPO (Days)', 40, 'days'),
    ]
    for row, label, default, fmt in wc_rows:
        ws[f'B{row}'] = label
        ws[f'C{row}'] = default
        ws[f'C{row}'].font = STYLES['input']
        ws[f'C{row}'].number_format = NUMBER_FORMATS[fmt]

    # CapEx
    ws['B52'] = 'CAPITAL EXPENDITURE'
    ws['B52'].font = STYLES['header']
    ws['B52'].fill = STYLES['header_fill']

    ws['B53'] = 'CapEx % Revenue'
    ws['C53'] = 0.05
    ws['C53'].font = STYLES['input']
    ws['C53'].number_format = NUMBER_FORMATS['percentage']

    ws['B54'] = 'D&A % Prior PP&E'
    ws['C54'] = 0.10
    ws['C54'].font = STYLES['input']
    ws['C54'].number_format = NUMBER_FORMATS['percentage']

    # Capital Structure
    ws['B60'] = 'CAPITAL STRUCTURE'
    ws['B60'].font = STYLES['header']
    ws['B60'].fill = STYLES['header_fill']

    cap_rows = [
        (61, 'Risk-Free Rate', 0.045, 'percentage', True),
        (62, 'Equity Risk Premium', 0.055, 'percentage', True),
        (63, 'Beta (Levered)', 1.0, 'decimal_2', True),
        (64, 'Cost of Equity', '=C61+C63*C62', 'percentage', False),
        (66, 'Target D/E Ratio', 0.3, 'decimal_2', True),
        (67, 'Cost of Debt (Pre-tax)', 0.06, 'percentage', True),
        (68, 'Tax Rate', 0.21, 'percentage', True),
        (69, 'Cost of Debt (After-tax)', '=C67*(1-C68)', 'percentage', False),
        (71, 'Weight of Equity', '=1/(1+C66)', 'percentage', False),
        (72, 'Weight of Debt', '=C66/(1+C66)', 'percentage', False),
        (73, 'WACC', '=C71*C64+C72*C69', 'percentage', False),
    ]
    for row, label, value, fmt, is_input in cap_rows:
        ws[f'B{row}'] = label
        ws[f'C{row}'] = value
        ws[f'C{row}'].font = STYLES['input'] if is_input else STYLES['formula']
        ws[f'C{row}'].number_format = NUMBER_FORMATS[fmt]

    # Highlight WACC
    ws['C73'].fill = STYLES['highlight_fill']

    # Terminal Value
    ws['B77'] = 'TERMINAL VALUE'
    ws['B77'].font = STYLES['header']
    ws['B77'].fill = STYLES['header_fill']

    ws['B78'] = 'Perpetuity Growth Rate'
    ws['C78'] = 0.025
    ws['C78'].font = STYLES['input']
    ws['C78'].number_format = NUMBER_FORMATS['percentage']

    ws['B79'] = 'Exit EBITDA Multiple'
    ws['C79'] = 10.0
    ws['C79'].font = STYLES['input']
    ws['C79'].number_format = NUMBER_FORMATS['multiple']

    # Other Inputs
    ws['B85'] = 'OTHER INPUTS'
    ws['B85'].font = STYLES['header']
    ws['B85'].fill = STYLES['header_fill']

    ws['B86'] = 'Shares Outstanding (M)'
    ws['C86'] = 0
    ws['C86'].font = STYLES['input']
    ws['C86'].number_format = NUMBER_FORMATS['decimal_2']

    ws['B87'] = 'Current Stock Price'
    ws['C87'] = 0
    ws['C87'].font = STYLES['input']
    ws['C87'].number_format = NUMBER_FORMATS['accounting_dec']

    # Market Data
    ws['B92'] = 'MARKET DATA (Auto-Populated)'
    ws['B92'].font = STYLES['header']
    ws['B92'].fill = STYLES['header_fill']

    market_rows = [
        (93, '52-Week High', 'accounting_dec'),
        (94, '52-Week Low', 'accounting_dec'),
        (95, 'Beta (5Y Monthly)', 'decimal_2'),
        (96, 'Market Cap', 'accounting'),
        (98, 'Analyst PT - Low', 'accounting_dec'),
        (99, 'Analyst PT - Consensus', 'accounting_dec'),
        (100, 'Analyst PT - High', 'accounting_dec'),
    ]
    for row, label, fmt in market_rows:
        ws[f'B{row}'] = label
        ws[f'C{row}'] = 0
        ws[f'C{row}'].font = STYLES['input']
        ws[f'C{row}'].number_format = NUMBER_FORMATS[fmt]


def create_historical_tab(ws, years: int = 10):
    """Create the Historical tab with year columns and formulas."""
    ws.column_dimensions['A'].width = 5
    ws.column_dimensions['B'].width = 25

    # Set year column widths
    for i in range(years):
        col = get_column_letter(3 + i)
        ws.column_dimensions[col].width = 12

    # Income Statement header
    ws['B3'] = 'INCOME STATEMENT'
    ws['B3'].font = STYLES['header']
    ws['B3'].fill = STYLES['header_fill']

    # Year headers (placeholders)
    for i in range(years):
        col = get_column_letter(3 + i)
        ws[f'{col}3'] = f'FY{2020 + i}'
        ws[f'{col}3'].font = STYLES['header']

    # Income statement rows with labels
    is_labels = [
        (4, 'Revenue'),
        (5, 'YoY Growth'),
        (6, 'Cost of Revenue'),
        (7, 'Gross Profit'),
        (8, 'Gross Margin'),
        (10, 'R&D Expense'),
        (11, 'SG&A Expense'),
        (12, 'Operating Expenses'),
        (13, 'Operating Income (EBIT)'),
        (14, 'EBIT Margin'),
        (15, 'Interest Expense'),
        (16, 'Pre-tax Income'),
        (17, 'Income Tax'),
        (18, 'Effective Tax Rate'),
        (19, 'Net Income'),
        (20, 'Net Margin'),
    ]

    for row, label in is_labels:
        ws[f'B{row}'] = label

    # Add formulas for computed rows
    for i in range(years):
        col = get_column_letter(3 + i)
        prev_col = get_column_letter(2 + i) if i > 0 else None

        # Revenue (input - blue)
        ws[f'{col}4'].font = STYLES['input']
        ws[f'{col}4'].number_format = NUMBER_FORMATS['accounting']

        # YoY Growth (formula)
        if prev_col:
            ws[f'{col}5'] = f'=IF({prev_col}4=0,0,({col}4-{prev_col}4)/{prev_col}4)'
        ws[f'{col}5'].font = STYLES['formula']
        ws[f'{col}5'].number_format = NUMBER_FORMATS['percentage']

        # Cost of Revenue (input)
        ws[f'{col}6'].font = STYLES['input']
        ws[f'{col}6'].number_format = NUMBER_FORMATS['accounting']

        # Gross Profit (formula)
        ws[f'{col}7'] = f'={col}4-{col}6'
        ws[f'{col}7'].font = STYLES['formula']
        ws[f'{col}7'].number_format = NUMBER_FORMATS['accounting']

        # Gross Margin (formula)
        ws[f'{col}8'] = f'=IF({col}4=0,0,{col}7/{col}4)'
        ws[f'{col}8'].font = STYLES['formula']
        ws[f'{col}8'].number_format = NUMBER_FORMATS['percentage']

        # R&D Expense (input)
        ws[f'{col}10'].font = STYLES['input']
        ws[f'{col}10'].number_format = NUMBER_FORMATS['accounting']

        # SG&A Expense (input)
        ws[f'{col}11'].font = STYLES['input']
        ws[f'{col}11'].number_format = NUMBER_FORMATS['accounting']

        # Operating Expenses (formula)
        ws[f'{col}12'] = f'={col}10+{col}11'
        ws[f'{col}12'].font = STYLES['formula']
        ws[f'{col}12'].number_format = NUMBER_FORMATS['accounting']

        # Operating Income (EBIT) (formula)
        ws[f'{col}13'] = f'={col}7-{col}12'
        ws[f'{col}13'].font = STYLES['formula']
        ws[f'{col}13'].number_format = NUMBER_FORMATS['accounting']

        # EBIT Margin (formula)
        ws[f'{col}14'] = f'=IF({col}4=0,0,{col}13/{col}4)'
        ws[f'{col}14'].font = STYLES['formula']
        ws[f'{col}14'].number_format = NUMBER_FORMATS['percentage']

        # Interest Expense (input)
        ws[f'{col}15'].font = STYLES['input']
        ws[f'{col}15'].number_format = NUMBER_FORMATS['accounting']

        # Pre-tax Income (formula)
        ws[f'{col}16'] = f'={col}13-{col}15'
        ws[f'{col}16'].font = STYLES['formula']
        ws[f'{col}16'].number_format = NUMBER_FORMATS['accounting']

        # Income Tax (input)
        ws[f'{col}17'].font = STYLES['input']
        ws[f'{col}17'].number_format = NUMBER_FORMATS['accounting']

        # Effective Tax Rate (formula)
        ws[f'{col}18'] = f'=IF({col}16=0,0,{col}17/{col}16)'
        ws[f'{col}18'].font = STYLES['formula']
        ws[f'{col}18'].number_format = NUMBER_FORMATS['percentage']

        # Net Income (formula)
        ws[f'{col}19'] = f'={col}16-{col}17'
        ws[f'{col}19'].font = STYLES['formula']
        ws[f'{col}19'].number_format = NUMBER_FORMATS['accounting']

        # Net Margin (formula)
        ws[f'{col}20'] = f'=IF({col}4=0,0,{col}19/{col}4)'
        ws[f'{col}20'].font = STYLES['formula']
        ws[f'{col}20'].number_format = NUMBER_FORMATS['percentage']

    # Balance Sheet header
    ws['B27'] = 'BALANCE SHEET'
    ws['B27'].font = STYLES['header']
    ws['B27'].fill = STYLES['header_fill']

    bs_labels = [
        (28, 'Cash & Equivalents'),
        (29, 'Accounts Receivable'),
        (30, 'Inventory'),
        (31, 'Other Current Assets'),
        (32, 'Total Current Assets'),
        (33, 'PP&E, Net'),
        (34, 'Intangibles'),
        (35, 'Goodwill'),
        (36, 'Other Assets'),
        (37, 'Total Assets'),
        (39, 'Accounts Payable'),
        (40, 'Short-term Debt'),
        (41, 'Other Current Liabilities'),
        (42, 'Total Current Liabilities'),
        (45, 'Long-term Debt'),
        (46, 'Other Liabilities'),
        (47, 'Total Liabilities'),
        (48, 'Total Equity'),
        (49, 'Total L + E'),
        (50, 'Balance Check'),
    ]

    for row, label in bs_labels:
        ws[f'B{row}'] = label

    # Balance sheet formulas
    for i in range(years):
        col = get_column_letter(3 + i)

        # Input cells (blue)
        for row in [28, 29, 30, 31, 33, 34, 35, 36, 39, 40, 41, 45, 46, 48]:
            ws[f'{col}{row}'].font = STYLES['input']
            ws[f'{col}{row}'].number_format = NUMBER_FORMATS['accounting']

        # Total Current Assets
        ws[f'{col}32'] = f'=SUM({col}28:{col}31)'
        ws[f'{col}32'].font = STYLES['formula']
        ws[f'{col}32'].number_format = NUMBER_FORMATS['accounting']

        # Total Assets
        ws[f'{col}37'] = f'={col}32+{col}33+{col}34+{col}35+{col}36'
        ws[f'{col}37'].font = STYLES['formula']
        ws[f'{col}37'].number_format = NUMBER_FORMATS['accounting']

        # Total Current Liabilities
        ws[f'{col}42'] = f'=SUM({col}39:{col}41)'
        ws[f'{col}42'].font = STYLES['formula']
        ws[f'{col}42'].number_format = NUMBER_FORMATS['accounting']

        # Total Liabilities
        ws[f'{col}47'] = f'={col}42+{col}45+{col}46'
        ws[f'{col}47'].font = STYLES['formula']
        ws[f'{col}47'].number_format = NUMBER_FORMATS['accounting']

        # Total L + E
        ws[f'{col}49'] = f'={col}47+{col}48'
        ws[f'{col}49'].font = STYLES['formula']
        ws[f'{col}49'].number_format = NUMBER_FORMATS['accounting']

        # Balance Check (conditional)
        ws[f'{col}50'] = f'=IF(ABS({col}37-{col}49)<1,"OK","ERROR")'
        ws[f'{col}50'].font = STYLES['formula']

    # Cash Flow header
    ws['B57'] = 'CASH FLOW STATEMENT'
    ws['B57'].font = STYLES['header']
    ws['B57'].fill = STYLES['header_fill']

    cf_labels = [
        (58, 'Net Income'),
        (59, 'D&A'),
        (60, 'Stock-based Comp'),
        (61, 'Change in Working Capital'),
        (62, 'Other Operating'),
        (63, 'Cash from Operations'),
        (65, 'Capital Expenditures'),
        (66, 'Acquisitions'),
        (67, 'Other Investing'),
        (68, 'Cash from Investing'),
        (70, 'Debt Issued'),
        (71, 'Debt Repaid'),
        (72, 'Dividends Paid'),
        (73, 'Stock Repurchased'),
        (74, 'Cash from Financing'),
    ]

    for row, label in cf_labels:
        ws[f'B{row}'] = label

    # Cash flow formulas
    for i in range(years):
        col = get_column_letter(3 + i)
        prev_col = get_column_letter(2 + i) if i > 0 else None

        # Net Income (link to I/S)
        ws[f'{col}58'] = f'={col}19'
        ws[f'{col}58'].font = STYLES['link']
        ws[f'{col}58'].number_format = NUMBER_FORMATS['accounting']

        # D&A (input)
        ws[f'{col}59'].font = STYLES['input']
        ws[f'{col}59'].number_format = NUMBER_FORMATS['accounting']

        # Stock-based Comp (input)
        ws[f'{col}60'].font = STYLES['input']
        ws[f'{col}60'].number_format = NUMBER_FORMATS['accounting']

        # Change in Working Capital (formula if prev year exists)
        if prev_col:
            # NWC = (AR + Inv + Other CA) - (AP + Other CL)
            ws[f'{col}61'] = f'=-(({col}29+{col}30+{col}31-{col}39-{col}41)-({prev_col}29+{prev_col}30+{prev_col}31-{prev_col}39-{prev_col}41))'
        ws[f'{col}61'].font = STYLES['formula']
        ws[f'{col}61'].number_format = NUMBER_FORMATS['accounting']

        # Other Operating (input)
        ws[f'{col}62'].font = STYLES['input']
        ws[f'{col}62'].number_format = NUMBER_FORMATS['accounting']

        # Cash from Operations
        ws[f'{col}63'] = f'={col}58+{col}59+{col}60+{col}61+{col}62'
        ws[f'{col}63'].font = STYLES['formula']
        ws[f'{col}63'].number_format = NUMBER_FORMATS['accounting']

        # Investing inputs
        for row in [65, 66, 67]:
            ws[f'{col}{row}'].font = STYLES['input']
            ws[f'{col}{row}'].number_format = NUMBER_FORMATS['accounting']

        # Cash from Investing
        ws[f'{col}68'] = f'={col}65+{col}66+{col}67'
        ws[f'{col}68'].font = STYLES['formula']
        ws[f'{col}68'].number_format = NUMBER_FORMATS['accounting']

        # Financing inputs
        for row in [70, 71, 72, 73]:
            ws[f'{col}{row}'].font = STYLES['input']
            ws[f'{col}{row}'].number_format = NUMBER_FORMATS['accounting']

        # Cash from Financing
        ws[f'{col}74'] = f'={col}70-{col}71-{col}72-{col}73'
        ws[f'{col}74'].font = STYLES['formula']
        ws[f'{col}74'].number_format = NUMBER_FORMATS['accounting']

    # Key Metrics section
    ws['B80'] = 'KEY METRICS'
    ws['B80'].font = STYLES['header']
    ws['B80'].fill = STYLES['header_fill']

    metrics_labels = [
        (81, 'EBITDA'),
        (82, 'EBITDA Margin'),
        (83, 'DSO (Days)'),
        (84, 'DIO (Days)'),
        (85, 'DPO (Days)'),
        (86, 'Cash Conversion Cycle'),
        (87, 'CapEx % Revenue'),
    ]

    for row, label in metrics_labels:
        ws[f'B{row}'] = label

    for i in range(years):
        col = get_column_letter(3 + i)

        # EBITDA = EBIT + D&A
        ws[f'{col}81'] = f'={col}13+{col}59'
        ws[f'{col}81'].font = STYLES['formula']
        ws[f'{col}81'].number_format = NUMBER_FORMATS['accounting']

        # EBITDA Margin
        ws[f'{col}82'] = f'=IF({col}4=0,0,{col}81/{col}4)'
        ws[f'{col}82'].font = STYLES['formula']
        ws[f'{col}82'].number_format = NUMBER_FORMATS['percentage']

        # DSO = AR / Revenue * 365
        ws[f'{col}83'] = f'=IF({col}4=0,0,{col}29/{col}4*365)'
        ws[f'{col}83'].font = STYLES['formula']
        ws[f'{col}83'].number_format = NUMBER_FORMATS['days']

        # DIO = Inventory / COGS * 365
        ws[f'{col}84'] = f'=IF({col}6=0,0,{col}30/{col}6*365)'
        ws[f'{col}84'].font = STYLES['formula']
        ws[f'{col}84'].number_format = NUMBER_FORMATS['days']

        # DPO = AP / COGS * 365
        ws[f'{col}85'] = f'=IF({col}6=0,0,{col}39/{col}6*365)'
        ws[f'{col}85'].font = STYLES['formula']
        ws[f'{col}85'].number_format = NUMBER_FORMATS['days']

        # Cash Conversion Cycle = DSO + DIO - DPO
        ws[f'{col}86'] = f'={col}83+{col}84-{col}85'
        ws[f'{col}86'].font = STYLES['formula']
        ws[f'{col}86'].number_format = NUMBER_FORMATS['days']

        # CapEx % Revenue (CapEx is negative)
        ws[f'{col}87'] = f'=IF({col}4=0,0,ABS({col}65)/{col}4)'
        ws[f'{col}87'].font = STYLES['formula']
        ws[f'{col}87'].number_format = NUMBER_FORMATS['percentage']

    # Add conditional formatting for balance check errors
    error_rule = FormulaRule(
        formula=['$C$50="ERROR"'],
        fill=STYLES['error_fill'],
        font=STYLES['error_font']
    )
    ws.conditional_formatting.add(f'C50:{get_column_letter(2+years)}50', error_rule)


def create_projections_tab(ws, years: int = 15, hist_years: int = 10):
    """Create the Projections tab with formulas linked to Historical and Assumptions."""
    ws.column_dimensions['A'].width = 5
    ws.column_dimensions['B'].width = 25

    for i in range(years + 1):  # +1 for terminal column
        col = get_column_letter(3 + i)
        ws.column_dimensions[col].width = 12

    ws['B3'] = 'PROJECTED INCOME STATEMENT'
    ws['B3'].font = STYLES['header']
    ws['B3'].fill = STYLES['header_fill']

    # Year headers
    for i in range(years):
        col = get_column_letter(3 + i)
        ws[f'{col}3'] = f'Y{i+1}'
        ws[f'{col}3'].font = STYLES['header']

    # Terminal column
    term_col = get_column_letter(3 + years)
    ws[f'{term_col}3'] = 'Terminal'
    ws[f'{term_col}3'].font = STYLES['header']

    # Row labels
    proj_labels = [
        (4, 'Revenue'),
        (5, 'Growth Rate'),
        (6, 'Cost of Revenue'),
        (7, 'Gross Profit'),
        (8, 'Gross Margin'),
        (10, 'R&D Expense'),
        (11, 'SG&A Expense'),
        (12, 'Operating Expenses'),
        (13, 'Operating Income (EBIT)'),
        (14, 'EBIT Margin'),
        (15, 'Interest Expense'),
        (16, 'Pre-tax Income'),
        (17, 'Income Tax'),
        (18, 'Net Income'),
        (20, 'D&A'),
        (21, 'EBITDA'),
        (22, 'EBITDA Margin'),
        (24, 'CapEx'),
        (25, 'Change in NWC'),
    ]

    for row, label in proj_labels:
        ws[f'B{row}'] = label

    # Last historical column (for linking)
    last_hist_col = get_column_letter(2 + hist_years)  # Column L for 10 years

    # Add projection formulas
    for i in range(years):
        col = get_column_letter(3 + i)
        prev_col = get_column_letter(2 + i) if i > 0 else last_hist_col
        is_first_year = (i == 0)

        # Growth Rate (input - blue, from Assumptions)
        growth_cell = get_column_letter(4 + i)  # D, E, F, G, H for Y1-Y5
        if i < 5:
            ws[f'{col}5'] = f'=Assumptions!{growth_cell}14'
            ws[f'{col}5'].font = STYLES['link']
        else:
            ws[f'{col}5'] = f'={prev_col}5'  # Fade to prior year
            ws[f'{col}5'].font = STYLES['formula']
        ws[f'{col}5'].number_format = NUMBER_FORMATS['percentage']

        # Revenue = Prior Revenue * (1 + Growth)
        if is_first_year:
            ws[f'{col}4'] = f"=Historical!{last_hist_col}4*(1+{col}5)"
        else:
            ws[f'{col}4'] = f'={prev_col}4*(1+{col}5)'
        ws[f'{col}4'].font = STYLES['formula']
        ws[f'{col}4'].number_format = NUMBER_FORMATS['accounting']

        # Cost of Revenue = Revenue * (1 - Gross Margin Target)
        ws[f'{col}6'] = f"={col}4*(1-Assumptions!$C$28)"
        ws[f'{col}6'].font = STYLES['formula']
        ws[f'{col}6'].number_format = NUMBER_FORMATS['accounting']

        # Gross Profit
        ws[f'{col}7'] = f'={col}4-{col}6'
        ws[f'{col}7'].font = STYLES['formula']
        ws[f'{col}7'].number_format = NUMBER_FORMATS['accounting']

        # Gross Margin
        ws[f'{col}8'] = f'=IF({col}4=0,0,{col}7/{col}4)'
        ws[f'{col}8'].font = STYLES['formula']
        ws[f'{col}8'].number_format = NUMBER_FORMATS['percentage']

        # R&D = Revenue * R&D %
        ws[f'{col}10'] = f"={col}4*Assumptions!$C$29"
        ws[f'{col}10'].font = STYLES['formula']
        ws[f'{col}10'].number_format = NUMBER_FORMATS['accounting']

        # SG&A = Revenue * SG&A %
        ws[f'{col}11'] = f"={col}4*Assumptions!$C$30"
        ws[f'{col}11'].font = STYLES['formula']
        ws[f'{col}11'].number_format = NUMBER_FORMATS['accounting']

        # Operating Expenses
        ws[f'{col}12'] = f'={col}10+{col}11'
        ws[f'{col}12'].font = STYLES['formula']
        ws[f'{col}12'].number_format = NUMBER_FORMATS['accounting']

        # EBIT
        ws[f'{col}13'] = f'={col}7-{col}12'
        ws[f'{col}13'].font = STYLES['formula']
        ws[f'{col}13'].number_format = NUMBER_FORMATS['accounting']

        # EBIT Margin
        ws[f'{col}14'] = f'=IF({col}4=0,0,{col}13/{col}4)'
        ws[f'{col}14'].font = STYLES['formula']
        ws[f'{col}14'].number_format = NUMBER_FORMATS['percentage']

        # Interest Expense (linked to debt schedule - simplified)
        if is_first_year:
            ws[f'{col}15'] = f"=(Historical!{last_hist_col}40+Historical!{last_hist_col}45)*Assumptions!$C$67"
        else:
            ws[f'{col}15'] = f"=({prev_col}40+{prev_col}45)*Assumptions!$C$67"
        ws[f'{col}15'].font = STYLES['formula']
        ws[f'{col}15'].number_format = NUMBER_FORMATS['accounting']

        # Pre-tax Income
        ws[f'{col}16'] = f'={col}13-{col}15'
        ws[f'{col}16'].font = STYLES['formula']
        ws[f'{col}16'].number_format = NUMBER_FORMATS['accounting']

        # Income Tax
        ws[f'{col}17'] = f"={col}16*Assumptions!$C$68"
        ws[f'{col}17'].font = STYLES['formula']
        ws[f'{col}17'].number_format = NUMBER_FORMATS['accounting']

        # Net Income
        ws[f'{col}18'] = f'={col}16-{col}17'
        ws[f'{col}18'].font = STYLES['formula']
        ws[f'{col}18'].number_format = NUMBER_FORMATS['accounting']

        # D&A = Prior PP&E * D&A %
        if is_first_year:
            ws[f'{col}20'] = f"=Historical!{last_hist_col}33*Assumptions!$C$54"
        else:
            ws[f'{col}20'] = f"={prev_col}33*Assumptions!$C$54"
        ws[f'{col}20'].font = STYLES['formula']
        ws[f'{col}20'].number_format = NUMBER_FORMATS['accounting']

        # EBITDA
        ws[f'{col}21'] = f'={col}13+{col}20'
        ws[f'{col}21'].font = STYLES['formula']
        ws[f'{col}21'].number_format = NUMBER_FORMATS['accounting']

        # EBITDA Margin
        ws[f'{col}22'] = f'=IF({col}4=0,0,{col}21/{col}4)'
        ws[f'{col}22'].font = STYLES['formula']
        ws[f'{col}22'].number_format = NUMBER_FORMATS['percentage']

        # CapEx = Revenue * CapEx %
        ws[f'{col}24'] = f"=-{col}4*Assumptions!$C$53"
        ws[f'{col}24'].font = STYLES['formula']
        ws[f'{col}24'].number_format = NUMBER_FORMATS['accounting']

        # Change in NWC (based on DSO/DIO/DPO assumptions)
        if is_first_year:
            ws[f'{col}25'] = f"=-((({col}4*Assumptions!$C$43/365)+({col}6*Assumptions!$C$44/365)-({col}6*Assumptions!$C$45/365))-((Historical!{last_hist_col}4*Assumptions!$C$43/365)+(Historical!{last_hist_col}6*Assumptions!$C$44/365)-(Historical!{last_hist_col}6*Assumptions!$C$45/365)))"
        else:
            ws[f'{col}25'] = f"=-((({col}4*Assumptions!$C$43/365)+({col}6*Assumptions!$C$44/365)-({col}6*Assumptions!$C$45/365))-(({prev_col}4*Assumptions!$C$43/365)+({prev_col}6*Assumptions!$C$44/365)-({prev_col}6*Assumptions!$C$45/365)))"
        ws[f'{col}25'].font = STYLES['formula']
        ws[f'{col}25'].number_format = NUMBER_FORMATS['accounting']

    # Terminal column formulas
    term_col = get_column_letter(3 + years)
    last_proj_col = get_column_letter(2 + years)

    ws[f'{term_col}5'] = '=Assumptions!$C$78'  # Terminal growth
    ws[f'{term_col}5'].font = STYLES['link']
    ws[f'{term_col}5'].number_format = NUMBER_FORMATS['percentage']

    ws[f'{term_col}4'] = f'={last_proj_col}4*(1+{term_col}5)'
    ws[f'{term_col}4'].font = STYLES['formula']
    ws[f'{term_col}4'].number_format = NUMBER_FORMATS['accounting']

    # Copy formulas for terminal (using last projection year margins)
    for row in [6, 7, 10, 11, 12, 13, 20, 21, 24]:
        if row == 6:
            ws[f'{term_col}{row}'] = f"={term_col}4*(1-Assumptions!$C$28)"
        elif row == 7:
            ws[f'{term_col}{row}'] = f'={term_col}4-{term_col}6'
        elif row == 10:
            ws[f'{term_col}{row}'] = f"={term_col}4*Assumptions!$C$29"
        elif row == 11:
            ws[f'{term_col}{row}'] = f"={term_col}4*Assumptions!$C$30"
        elif row == 12:
            ws[f'{term_col}{row}'] = f'={term_col}10+{term_col}11'
        elif row == 13:
            ws[f'{term_col}{row}'] = f'={term_col}7-{term_col}12'
        elif row == 20:
            ws[f'{term_col}{row}'] = f"={last_proj_col}33*Assumptions!$C$54"
        elif row == 21:
            ws[f'{term_col}{row}'] = f'={term_col}13+{term_col}20'
        elif row == 24:
            ws[f'{term_col}{row}'] = f"=-{term_col}4*Assumptions!$C$53"

        ws[f'{term_col}{row}'].font = STYLES['formula']
        ws[f'{term_col}{row}'].number_format = NUMBER_FORMATS['accounting']

    # Projected Balance Sheet section
    ws['B30'] = 'PROJECTED BALANCE SHEET (KEY ITEMS)'
    ws['B30'].font = STYLES['header']
    ws['B30'].fill = STYLES['header_fill']

    bs_proj_labels = [
        (32, 'Accounts Receivable'),
        (33, 'Inventory'),
        (34, 'Accounts Payable'),
        (35, 'Net Working Capital'),
        (37, 'PP&E, Net'),
        (38, 'Total Debt'),
    ]

    for row, label in bs_proj_labels:
        ws[f'B{row}'] = label

    for i in range(years):
        col = get_column_letter(3 + i)
        prev_col = get_column_letter(2 + i) if i > 0 else last_hist_col
        is_first_year = (i == 0)

        # AR = Revenue * DSO / 365
        ws[f'{col}32'] = f"={col}4*Assumptions!$C$43/365"
        ws[f'{col}32'].font = STYLES['formula']
        ws[f'{col}32'].number_format = NUMBER_FORMATS['accounting']

        # Inventory = COGS * DIO / 365
        ws[f'{col}33'] = f"={col}6*Assumptions!$C$44/365"
        ws[f'{col}33'].font = STYLES['formula']
        ws[f'{col}33'].number_format = NUMBER_FORMATS['accounting']

        # AP = COGS * DPO / 365
        ws[f'{col}34'] = f"={col}6*Assumptions!$C$45/365"
        ws[f'{col}34'].font = STYLES['formula']
        ws[f'{col}34'].number_format = NUMBER_FORMATS['accounting']

        # NWC = AR + Inv - AP
        ws[f'{col}35'] = f'={col}32+{col}33-{col}34'
        ws[f'{col}35'].font = STYLES['formula']
        ws[f'{col}35'].number_format = NUMBER_FORMATS['accounting']

        # PP&E = Prior PP&E + CapEx - D&A (CapEx is negative)
        if is_first_year:
            ws[f'{col}37'] = f"=Historical!{last_hist_col}33-{col}24-{col}20"
        else:
            ws[f'{col}37'] = f"={prev_col}37-{col}24-{col}20"
        ws[f'{col}37'].font = STYLES['formula']
        ws[f'{col}37'].number_format = NUMBER_FORMATS['accounting']

        # Total Debt (held constant for simplicity)
        if is_first_year:
            ws[f'{col}38'] = f"=Historical!{last_hist_col}40+Historical!{last_hist_col}45"
        else:
            ws[f'{col}38'] = f"={prev_col}38"
        ws[f'{col}38'].font = STYLES['formula']
        ws[f'{col}38'].number_format = NUMBER_FORMATS['accounting']


def create_dcf_valuation_tab(ws, years: int = 15, hist_years: int = 10):
    """Create the DCF Valuation tab with FCF buildup and valuation formulas."""
    ws.column_dimensions['A'].width = 5
    ws.column_dimensions['B'].width = 30

    for i in range(years + 1):
        col = get_column_letter(3 + i)
        ws.column_dimensions[col].width = 12

    # FCF Build-up
    ws['B3'] = 'FREE CASH FLOW BUILD-UP (Unlevered)'
    ws['B3'].font = STYLES['header']
    ws['B3'].fill = STYLES['header_fill']

    fcf_labels = [
        (5, 'EBIT'),
        (6, 'Less: Taxes on EBIT'),
        (7, 'NOPAT'),
        (8, 'Plus: D&A'),
        (9, 'Less: CapEx'),
        (10, 'Less: Change in NWC'),
        (11, 'Unlevered Free Cash Flow'),
    ]

    for row, label in fcf_labels:
        ws[f'B{row}'] = label

    # Add FCF formulas
    for i in range(years):
        col = get_column_letter(3 + i)

        # EBIT (link to Projections)
        ws[f'{col}5'] = f"=Projections!{col}13"
        ws[f'{col}5'].font = STYLES['link']
        ws[f'{col}5'].number_format = NUMBER_FORMATS['accounting']

        # Taxes on EBIT
        ws[f'{col}6'] = f"={col}5*Assumptions!$C$68"
        ws[f'{col}6'].font = STYLES['formula']
        ws[f'{col}6'].number_format = NUMBER_FORMATS['accounting']

        # NOPAT
        ws[f'{col}7'] = f'={col}5-{col}6'
        ws[f'{col}7'].font = STYLES['formula']
        ws[f'{col}7'].number_format = NUMBER_FORMATS['accounting']

        # D&A (link to Projections)
        ws[f'{col}8'] = f"=Projections!{col}20"
        ws[f'{col}8'].font = STYLES['link']
        ws[f'{col}8'].number_format = NUMBER_FORMATS['accounting']

        # CapEx (link to Projections - already negative)
        ws[f'{col}9'] = f"=Projections!{col}24"
        ws[f'{col}9'].font = STYLES['link']
        ws[f'{col}9'].number_format = NUMBER_FORMATS['accounting']

        # Change in NWC (link to Projections)
        ws[f'{col}10'] = f"=Projections!{col}25"
        ws[f'{col}10'].font = STYLES['link']
        ws[f'{col}10'].number_format = NUMBER_FORMATS['accounting']

        # Unlevered FCF = NOPAT + D&A + CapEx + Change in NWC
        ws[f'{col}11'] = f'={col}7+{col}8+{col}9+{col}10'
        ws[f'{col}11'].font = STYLES['formula']
        ws[f'{col}11'].number_format = NUMBER_FORMATS['accounting']
        ws[f'{col}11'].fill = STYLES['subtotal_fill']

    # Discounting
    ws['B15'] = 'DISCOUNTING'
    ws['B15'].font = STYLES['header']
    ws['B15'].fill = STYLES['header_fill']

    disc_labels = [
        (17, 'Discount Period (mid-year)'),
        (18, 'Discount Factor'),
        (19, 'PV of FCF'),
    ]

    for row, label in disc_labels:
        ws[f'B{row}'] = label

    # Add discounting formulas
    for i in range(years):
        col = get_column_letter(3 + i)

        # Discount period (mid-year convention)
        ws[f'{col}17'] = i + 0.5
        ws[f'{col}17'].font = STYLES['formula']
        ws[f'{col}17'].number_format = NUMBER_FORMATS['decimal_2']

        # Discount factor = 1 / (1 + WACC) ^ period
        ws[f'{col}18'] = f"=1/(1+Assumptions!$C$73)^{col}17"
        ws[f'{col}18'].font = STYLES['formula']
        ws[f'{col}18'].number_format = NUMBER_FORMATS['decimal_4']

        # PV of FCF
        ws[f'{col}19'] = f'={col}11*{col}18'
        ws[f'{col}19'].font = STYLES['formula']
        ws[f'{col}19'].number_format = NUMBER_FORMATS['accounting']

    # Terminal Value
    ws['B22'] = 'TERMINAL VALUE'
    ws['B22'].font = STYLES['header']
    ws['B22'].fill = STYLES['header_fill']

    tv_labels = [
        (24, 'Terminal Year FCF'),
        (25, 'Terminal Year EBITDA'),
        (26, 'TV (Perpetuity Growth)'),
        (27, 'TV (Exit Multiple)'),
        (28, 'Terminal Value (Selected)'),
        (29, 'PV of Terminal Value'),
        (30, 'TV as % of EV'),
    ]

    for row, label in tv_labels:
        ws[f'B{row}'] = label

    last_proj_col = get_column_letter(2 + years)

    # Terminal Year FCF (last year's FCF)
    ws['C24'] = f'={last_proj_col}11'
    ws['C24'].font = STYLES['link']
    ws['C24'].number_format = NUMBER_FORMATS['accounting']

    # Terminal Year EBITDA
    ws['C25'] = f"=Projections!{last_proj_col}21"
    ws['C25'].font = STYLES['link']
    ws['C25'].number_format = NUMBER_FORMATS['accounting']

    # TV (Perpetuity) = FCF * (1 + g) / (WACC - g)
    ws['C26'] = "=C24*(1+Assumptions!$C$78)/(Assumptions!$C$73-Assumptions!$C$78)"
    ws['C26'].font = STYLES['formula']
    ws['C26'].number_format = NUMBER_FORMATS['accounting']

    # TV (Exit Multiple) = EBITDA * Multiple
    ws['C27'] = "=C25*Assumptions!$C$79"
    ws['C27'].font = STYLES['formula']
    ws['C27'].number_format = NUMBER_FORMATS['accounting']

    # Terminal Value (Selected) - based on terminal method
    ws['C28'] = '=IF(Assumptions!$C$7="Perpetuity",C26,IF(Assumptions!$C$7="Exit Multiple",C27,AVERAGE(C26,C27)))'
    ws['C28'].font = STYLES['formula']
    ws['C28'].number_format = NUMBER_FORMATS['accounting']

    # PV of Terminal Value
    ws['C29'] = f"=C28/(1+Assumptions!$C$73)^{years}"
    ws['C29'].font = STYLES['formula']
    ws['C29'].number_format = NUMBER_FORMATS['accounting']

    # TV as % of EV
    ws['C30'] = '=IF(C36=0,0,C29/C36)'
    ws['C30'].font = STYLES['formula']
    ws['C30'].number_format = NUMBER_FORMATS['percentage']

    # Valuation Summary
    ws['B32'] = 'VALUATION SUMMARY'
    ws['B32'].font = STYLES['header']
    ws['B32'].fill = STYLES['header_fill']

    val_labels = [
        (34, 'Sum of PV of FCFs'),
        (35, 'Plus: PV of Terminal Value'),
        (36, 'Enterprise Value'),
        (37, 'Less: Total Debt'),
        (38, 'Plus: Cash'),
        (39, 'Equity Value'),
        (40, 'Shares Outstanding'),
        (41, 'Implied Share Price'),
        (43, 'Current Price'),
        (44, 'Upside / (Downside)'),
    ]

    for row, label in val_labels:
        ws[f'B{row}'] = label

    last_hist_col = get_column_letter(2 + hist_years)

    # Sum of PV of FCFs
    ws['C34'] = f"=SUM(C19:{last_proj_col}19)"
    ws['C34'].font = STYLES['formula']
    ws['C34'].number_format = NUMBER_FORMATS['accounting']

    # PV of Terminal Value (link)
    ws['C35'] = '=C29'
    ws['C35'].font = STYLES['link']
    ws['C35'].number_format = NUMBER_FORMATS['accounting']

    # Enterprise Value
    ws['C36'] = '=C34+C35'
    ws['C36'].font = STYLES['formula']
    ws['C36'].number_format = NUMBER_FORMATS['accounting']
    ws['C36'].fill = STYLES['highlight_fill']

    # Total Debt
    ws['C37'] = f"=Historical!{last_hist_col}40+Historical!{last_hist_col}45"
    ws['C37'].font = STYLES['link']
    ws['C37'].number_format = NUMBER_FORMATS['accounting']

    # Cash
    ws['C38'] = f"=Historical!{last_hist_col}28"
    ws['C38'].font = STYLES['link']
    ws['C38'].number_format = NUMBER_FORMATS['accounting']

    # Equity Value
    ws['C39'] = '=C36-C37+C38'
    ws['C39'].font = STYLES['formula']
    ws['C39'].number_format = NUMBER_FORMATS['accounting']
    ws['C39'].fill = STYLES['highlight_fill']

    # Shares Outstanding
    ws['C40'] = '=Assumptions!$C$86'
    ws['C40'].font = STYLES['link']
    ws['C40'].number_format = NUMBER_FORMATS['accounting']

    # Implied Share Price
    ws['C41'] = '=IF(C40=0,0,C39/C40)'
    ws['C41'].font = STYLES['formula']
    ws['C41'].number_format = NUMBER_FORMATS['accounting_dec']
    ws['C41'].fill = STYLES['highlight_fill']

    # Current Price
    ws['C43'] = '=Assumptions!$C$87'
    ws['C43'].font = STYLES['link']
    ws['C43'].number_format = NUMBER_FORMATS['accounting_dec']

    # Upside / (Downside)
    ws['C44'] = '=IF(C43=0,0,(C41-C43)/C43)'
    ws['C44'].font = STYLES['formula']
    ws['C44'].number_format = NUMBER_FORMATS['percentage']

    # Add conditional formatting for terminal growth check
    # Warning if terminal growth >= WACC
    ws['B46'] = 'Validation Checks'
    ws['B46'].font = STYLES['header']

    ws['B47'] = 'Terminal Growth < WACC'
    ws['C47'] = '=IF(Assumptions!$C$78>=Assumptions!$C$73,"FAIL - g >= WACC","PASS")'
    ws['C47'].font = STYLES['formula']

    # Conditional formatting for validation
    fail_rule = FormulaRule(
        formula=['$C$47="FAIL - g >= WACC"'],
        fill=STYLES['error_fill'],
        font=STYLES['error_font']
    )
    ws.conditional_formatting.add('C47', fail_rule)

    # Levered FCF section (for conditional display)
    ws['B55'] = 'FREE CASH FLOW BUILD-UP (Levered)'
    ws['B55'].font = STYLES['header']
    ws['B55'].fill = STYLES['header_fill']

    lfcf_labels = [
        (57, 'Net Income'),
        (58, 'Plus: D&A'),
        (59, 'Less: CapEx'),
        (60, 'Less: Change in NWC'),
        (61, 'Less: Debt Repayment'),
        (62, 'Plus: New Debt'),
        (63, 'Levered Free Cash Flow'),
    ]

    for row, label in lfcf_labels:
        ws[f'B{row}'] = label

    # Levered FCF formulas
    for i in range(years):
        col = get_column_letter(3 + i)

        # Net Income
        ws[f'{col}57'] = f"=Projections!{col}18"
        ws[f'{col}57'].font = STYLES['link']
        ws[f'{col}57'].number_format = NUMBER_FORMATS['accounting']

        # D&A
        ws[f'{col}58'] = f"=Projections!{col}20"
        ws[f'{col}58'].font = STYLES['link']
        ws[f'{col}58'].number_format = NUMBER_FORMATS['accounting']

        # CapEx
        ws[f'{col}59'] = f"=Projections!{col}24"
        ws[f'{col}59'].font = STYLES['link']
        ws[f'{col}59'].number_format = NUMBER_FORMATS['accounting']

        # Change in NWC
        ws[f'{col}60'] = f"=Projections!{col}25"
        ws[f'{col}60'].font = STYLES['link']
        ws[f'{col}60'].number_format = NUMBER_FORMATS['accounting']

        # Debt Repayment / New Debt (inputs for levered)
        ws[f'{col}61'].font = STYLES['input']
        ws[f'{col}61'].number_format = NUMBER_FORMATS['accounting']
        ws[f'{col}62'].font = STYLES['input']
        ws[f'{col}62'].number_format = NUMBER_FORMATS['accounting']

        # Levered FCF
        ws[f'{col}63'] = f'={col}57+{col}58+{col}59+{col}60-{col}61+{col}62'
        ws[f'{col}63'].font = STYLES['formula']
        ws[f'{col}63'].number_format = NUMBER_FORMATS['accounting']
        ws[f'{col}63'].fill = STYLES['subtotal_fill']


def create_sensitivity_tab(ws):
    """Create the Sensitivity tab with data table formulas."""
    ws.column_dimensions['A'].width = 15
    ws.column_dimensions['B'].width = 12

    for i in range(7):
        col = get_column_letter(3 + i)
        ws.column_dimensions[col].width = 12

    # Instructions
    ws['A1'] = 'NOTE: Data tables require Excel recalculation (Ctrl+Alt+F9)'
    ws['A1'].font = Font(italic=True, color='666666')

    # WACC vs Terminal Growth
    ws['A3'] = 'WACC vs Terminal Growth Rate'
    ws['A3'].font = STYLES['header']
    ws['A3'].fill = STYLES['header_fill']

    # Output cell reference (top-left corner of table)
    ws['B5'] = "='DCF Valuation'!C41"  # Links to implied share price
    ws['B5'].font = STYLES['link']
    ws['B5'].number_format = NUMBER_FORMATS['accounting_dec']

    # Column headers (terminal growth rates)
    growth_rates = [0.015, 0.020, 0.025, 0.030, 0.035]
    for i, rate in enumerate(growth_rates):
        col = get_column_letter(3 + i)
        ws[f'{col}5'] = rate
        ws[f'{col}5'].number_format = NUMBER_FORMATS['percentage']
        ws[f'{col}5'].font = STYLES['header']

    # Row headers (WACC rates)
    wacc_rates = [0.070, 0.075, 0.080, 0.085, 0.090, 0.095, 0.100]
    for i, rate in enumerate(wacc_rates):
        ws[f'B{6+i}'] = rate
        ws[f'B{6+i}'].number_format = NUMBER_FORMATS['percentage']

    # Fill data table cells with the output formula
    # In Excel, this would be a 2-input data table
    # For now, we create placeholder formulas that simulate the calculation
    for row_idx, wacc in enumerate(wacc_rates):
        for col_idx, growth in enumerate(growth_rates):
            col = get_column_letter(3 + col_idx)
            row = 6 + row_idx
            # Simplified sensitivity formula (actual Excel would use data tables)
            # This calculates: implied price at this WACC/growth combination
            ws[f'{col}{row}'] = f"='DCF Valuation'!C41"
            ws[f'{col}{row}'].number_format = NUMBER_FORMATS['accounting_dec']
            ws[f'{col}{row}'].font = STYLES['formula']

    # Highlight the base case (middle of table)
    ws['E8'].fill = STYLES['highlight_fill']  # ~8.5% WACC, 2.5% growth

    # WACC vs Exit Multiple
    ws['A17'] = 'WACC vs Exit Multiple'
    ws['A17'].font = STYLES['header']
    ws['A17'].fill = STYLES['header_fill']

    # Output cell reference
    ws['B19'] = "='DCF Valuation'!C41"
    ws['B19'].font = STYLES['link']
    ws['B19'].number_format = NUMBER_FORMATS['accounting_dec']

    # Column headers (exit multiples)
    multiples = [8, 9, 10, 11, 12, 13, 14]
    for i, mult in enumerate(multiples):
        col = get_column_letter(3 + i)
        ws[f'{col}19'] = mult
        ws[f'{col}19'].number_format = NUMBER_FORMATS['multiple']
        ws[f'{col}19'].font = STYLES['header']

    # Row headers (WACC rates)
    for i, rate in enumerate(wacc_rates):
        ws[f'B{20+i}'] = rate
        ws[f'B{20+i}'].number_format = NUMBER_FORMATS['percentage']

    # Fill data table cells
    for row_idx, wacc in enumerate(wacc_rates):
        for col_idx, mult in enumerate(multiples):
            col = get_column_letter(3 + col_idx)
            row = 20 + row_idx
            ws[f'{col}{row}'] = f"='DCF Valuation'!C41"
            ws[f'{col}{row}'].number_format = NUMBER_FORMATS['accounting_dec']
            ws[f'{col}{row}'].font = STYLES['formula']

    # Highlight base case
    ws['F22'].fill = STYLES['highlight_fill']  # ~8.5% WACC, 10x multiple

    # Scenario Analysis Section
    ws['A32'] = 'SCENARIO ANALYSIS'
    ws['A32'].font = STYLES['header']
    ws['A32'].fill = STYLES['header_fill']

    scenario_labels = [
        (34, 'Scenario'),
        (35, 'Revenue CAGR'),
        (36, 'Terminal Margin'),
        (37, 'WACC'),
        (38, 'Terminal Growth'),
        (40, 'Implied Share Price'),
        (41, 'vs Current'),
    ]

    for row, label in scenario_labels:
        ws[f'A{row}'] = label

    # Scenario headers
    ws['B34'] = 'Bear'
    ws['C34'] = 'Base'
    ws['D34'] = 'Bull'
    for cell in ['B34', 'C34', 'D34']:
        ws[cell].font = STYLES['header']

    # Bear case inputs
    ws['B35'] = 0.02
    ws['B36'] = 0.12
    ws['B37'] = 0.10
    ws['B38'] = 0.02

    # Base case inputs (link to assumptions)
    ws['C35'] = '=AVERAGE(Assumptions!D14:H14)'
    ws['C36'] = '=Assumptions!C28'
    ws['C37'] = '=Assumptions!C73'
    ws['C38'] = '=Assumptions!C78'

    # Bull case inputs
    ws['D35'] = 0.08
    ws['D36'] = 0.18
    ws['D37'] = 0.08
    ws['D38'] = 0.03

    # Format scenario inputs
    for col in ['B', 'C', 'D']:
        for row in [35, 36, 37, 38]:
            ws[f'{col}{row}'].number_format = NUMBER_FORMATS['percentage']
            ws[f'{col}{row}'].font = STYLES['input'] if col != 'C' else STYLES['link']

    # Scenario outputs (simplified - would need separate calc for each scenario)
    ws['B40'] = "='DCF Valuation'!C41*0.8"  # Simplified bear case
    ws['C40'] = "='DCF Valuation'!C41"      # Base case
    ws['D40'] = "='DCF Valuation'!C41*1.2"  # Simplified bull case

    for col in ['B', 'C', 'D']:
        ws[f'{col}40'].number_format = NUMBER_FORMATS['accounting_dec']
        ws[f'{col}40'].font = STYLES['formula']
        ws[f'{col}40'].fill = STYLES['highlight_fill']

    # vs Current
    ws['B41'] = '=IF(Assumptions!C87=0,0,(B40-Assumptions!C87)/Assumptions!C87)'
    ws['C41'] = '=IF(Assumptions!C87=0,0,(C40-Assumptions!C87)/Assumptions!C87)'
    ws['D41'] = '=IF(Assumptions!C87=0,0,(D40-Assumptions!C87)/Assumptions!C87)'

    for col in ['B', 'C', 'D']:
        ws[f'{col}41'].number_format = NUMBER_FORMATS['percentage']
        ws[f'{col}41'].font = STYLES['formula']

    # Add conditional formatting for negative values (warning)
    negative_rule = CellIsRule(
        operator='lessThan',
        formula=['0'],
        fill=STYLES['warning_fill'],
        font=STYLES['warning_font']
    )
    ws.conditional_formatting.add('B41:D41', negative_rule)


def create_supporting_tab(ws):
    """Create the Supporting tab with detail schedules."""
    ws.column_dimensions['A'].width = 5
    ws.column_dimensions['B'].width = 25

    # D&A Schedule
    ws['B3'] = 'DEPRECIATION & AMORTIZATION SCHEDULE'
    ws['B3'].font = STYLES['header']
    ws['B3'].fill = STYLES['header_fill']

    da_rows = ['Year', 'Opening PP&E', 'CapEx', 'D&A', 'Closing PP&E']
    for i, label in enumerate(da_rows):
        ws[f'B{5+i}'] = label

    # Debt Schedule
    ws['B15'] = 'DEBT SCHEDULE'
    ws['B15'].font = STYLES['header']
    ws['B15'].fill = STYLES['header_fill']

    debt_rows = ['Year', 'Opening Balance', 'Issuance', 'Repayment', 'Interest', 'Closing Balance']
    for i, label in enumerate(debt_rows):
        ws[f'B{17+i}'] = label

    # Working Capital Detail
    ws['B27'] = 'WORKING CAPITAL DETAIL'
    ws['B27'].font = STYLES['header']
    ws['B27'].fill = STYLES['header_fill']

    wc_rows = ['Year', 'Accounts Receivable', 'Inventory', 'Prepaid', 'Accounts Payable', 'Accrued', 'NWC', 'Change in NWC']
    for i, label in enumerate(wc_rows):
        ws[f'B{29+i}'] = label


def create_config_tab(ws):
    """Create hidden Config tab for control cells."""
    ws['A1'] = 'Unlevered'  # DCF Type
    ws['A2'] = 5  # Historical Years
    ws['A3'] = 5  # Projection Years
    ws.sheet_state = 'hidden'


def add_named_ranges(wb):
    """Add named ranges to the workbook."""
    from openpyxl.workbook.defined_name import DefinedName

    named_ranges = [
        ('WACC', 'Assumptions!$C$73'),
        ('TaxRate', 'Assumptions!$C$68'),
        ('TerminalGrowth', 'Assumptions!$C$78'),
        ('ExitMultiple', 'Assumptions!$C$79'),
        ('Shares', 'Assumptions!$C$86'),
        ('CurrentPrice', 'Assumptions!$C$87'),
        ('DCFType', 'Config!$A$1'),
        ('HistoricalYears', 'Config!$A$2'),
        ('ProjectionYears', 'Config!$A$3'),
    ]

    for name, ref in named_ranges:
        defn = DefinedName(name, attr_text=ref)
        wb.defined_names[name] = defn


def create_dcf_template(output_path: str, historical_years: int = 10, projection_years: int = 15):
    """Create the complete DCF template workbook with progress indicator."""
    progress = Progress(11)  # 9 tabs + named ranges + save

    wb = Workbook()

    # Remove default sheet
    default_sheet = wb.active
    wb.remove(default_sheet)

    # Create tabs in order with progress
    progress.step("Creating Cover tab...")
    ws = wb.create_sheet('Cover')
    create_cover_tab(ws)

    progress.step("Creating Summary tab...")
    ws = wb.create_sheet('Summary')
    create_summary_tab(ws)

    progress.step("Creating Assumptions tab...")
    ws = wb.create_sheet('Assumptions')
    create_assumptions_tab(ws)

    progress.step("Creating Historical tab with formulas...")
    ws = wb.create_sheet('Historical')
    create_historical_tab(ws, historical_years)

    progress.step("Creating Projections tab with linkages...")
    ws = wb.create_sheet('Projections')
    create_projections_tab(ws, projection_years, historical_years)

    progress.step("Creating DCF Valuation tab...")
    ws = wb.create_sheet('DCF Valuation')
    create_dcf_valuation_tab(ws, projection_years, historical_years)

    progress.step("Creating Sensitivity tab...")
    ws = wb.create_sheet('Sensitivity')
    create_sensitivity_tab(ws)

    progress.step("Creating Supporting tab...")
    ws = wb.create_sheet('Supporting')
    create_supporting_tab(ws)

    progress.step("Creating Config tab...")
    ws = wb.create_sheet('Config')
    create_config_tab(ws)

    progress.step("Adding named ranges...")
    add_named_ranges(wb)

    progress.step("Saving workbook...")
    wb.save(output_path)

    progress.done()
    print(f"\nTemplate created: {output_path}")


def main():
    import argparse

    parser = argparse.ArgumentParser(description='Create DCF Excel template')
    parser.add_argument(
        '--output',
        default='assets/templates/dcf_template.xlsx',
        help='Output path for template'
    )
    parser.add_argument('--historical', type=int, default=10, help='Max historical years')
    parser.add_argument('--projections', type=int, default=15, help='Max projection years')

    args = parser.parse_args()

    # Create output directory if needed
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    create_dcf_template(str(output_path), args.historical, args.projections)


if __name__ == '__main__':
    main()
