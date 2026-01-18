# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Finskills is a DCF (Discounted Cash Flow) valuation model generator that creates professional Excel workbooks for financial analysis. It integrates SEC EDGAR financial data with user-provided assumptions to produce publication-quality valuation models.

## Commands

```bash
# Install dependencies
pip install openpyxl yfinance

# Fetch SEC EDGAR financial data (requires email for SEC API)
python3 dcf-model/scripts/fetch_edgar_data.py TICKER user@email.com 5

# Parse raw EDGAR data into structured financials
python3 dcf-model/scripts/parse_financial_statements.py TICKER_edgar_data.json

# Calculate derived metrics (growth rates, margins, ratios)
python3 dcf-model/scripts/calculate_metrics.py TICKER_parsed_financials.json

# Fetch real-time market data (stock price, beta, analyst targets)
python3 dcf-model/scripts/fetch_market_data.py TICKER

# Validate assumptions before Excel generation
python3 dcf-model/scripts/validate_assumptions.py assumptions.json

# Generate DCF Excel workbook
python3 dcf-model/scripts/populate_template.py --template dcf-model/assets/templates/dcf_template.xlsx --output TICKER_DCF_Model.xlsx --company TICKER --assumptions assumptions.json --financials TICKER_parsed_financials.json --market-data TICKER_market_data.json

# Validate generated Excel template
python3 dcf-model/scripts/validate_template.py TICKER_DCF_Model.xlsx
```

## Architecture

### 5-Phase Workflow

1. **Configuration** - User selects DCF type (Unlevered/Levered), complexity, projection period, terminal value method
2. **Data Acquisition** - Scripts fetch SEC EDGAR data, parse into structured financials, calculate metrics, fetch market data
3. **Assumption Gathering** - Collect 9 categories of assumptions (revenue, costs, working capital, CapEx, capital structure, terminal value, market data, balance sheet)
4. **Excel Generation** - Copy pre-built template, populate with data/assumptions, configure sections
5. **Verification** - Validate formulas, ensure balance sheet balances, verify terminal growth < WACC

### Directory Structure

```
dcf-model/
├── scripts/                    # Python automation (9 scripts, ~4400 lines)
│   ├── fetch_edgar_data.py     # SEC EDGAR API integration
│   ├── parse_financial_statements.py
│   ├── calculate_metrics.py
│   ├── fetch_market_data.py    # yfinance integration
│   ├── validate_assumptions.py
│   ├── populate_template.py    # Excel generation
│   ├── validate_template.py
│   ├── create_template.py
│   └── circularity_solver.py
├── assets/templates/           # Pre-built Excel template
│   └── dcf_template.xlsx       # Master template (8 tabs)
├── references/                 # Technical documentation
│   ├── dcf-methodology.md      # Financial formulas and theory
│   ├── excel-architecture.md   # Template design specification
│   ├── sec-edgar-api.md        # API reference
│   └── assumption-questionnaire.md
├── SKILL.md                    # Claude skill definition
└── USER_GUIDE.md               # End-user documentation
```

### Excel Template Structure (8 Tabs)

| Tab | Purpose |
|-----|---------|
| Cover | Model identification, disclaimer |
| Summary | Valuation dashboard, football field chart |
| Assumptions | 9 sections of user inputs (blue text) |
| Historical | 10-year historical financials |
| Projections | 15-year forecast, integrated 3-statement model |
| DCF Valuation | FCF build-up, discount factors, NPV, terminal value |
| Sensitivity | 2-variable data tables, Bull/Base/Bear scenarios |
| Supporting | D&A, debt, working capital schedules |

### Data Flow

```
SEC EDGAR API → fetch_edgar_data.py → parse_financial_statements.py → calculate_metrics.py
                                                                              ↓
yfinance API → fetch_market_data.py ────────────────────────────────→ populate_template.py
                                                                              ↓
User Assumptions → validate_assumptions.py ──────────────────────────→ [TICKER]_DCF_Model.xlsx
```

## Key Conventions

### Financial Data Structures
Scripts use Python dataclasses for structured financial data:
- `IncomeStatement`, `BalanceSheet`, `CashFlowStatement` in parse_financial_statements.py
- `ValidationIssue` and `AssumptionValidator` in validate_assumptions.py

### Excel Color Coding
- **Blue text** - User inputs (hardcoded values)
- **Black text** - Formulas
- **Green text** - Cross-sheet references
- **Yellow fill** - Key assumptions requiring review

### SEC EDGAR Rate Limiting
The SEC enforces 10 requests/second. Scripts include 100ms delays between requests.

### Validation Constraints
- Terminal growth rate must be < WACC
- Balance sheet must balance (Assets = Liabilities + Equity)
- All 9 assumption categories must be provided (no defaults)

## External Dependencies

- **openpyxl** - Excel file manipulation
- **yfinance** - Real-time market data
- **SEC EDGAR API** - Historical financials (no API key required)
