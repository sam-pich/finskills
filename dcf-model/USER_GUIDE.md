# DCF Model Skill - User Guide

## 1. Introduction

The DCF Model skill generates professional-grade Discounted Cash Flow valuation models in Excel. Simply provide a company ticker, answer questions about your assumptions, and receive a complete multi-tab workbook with integrated financial statements, DCF calculations, and sensitivity analysis.

**What you need:** Claude Code installed and a company ticker symbol (e.g., AAPL, MSFT)

**What you get:** An 8-tab Excel workbook containing historical financials, projections, DCF valuation, and sensitivity tables - ready for investment analysis or presentation.

---

## 2. Installation

### Prerequisites

- Claude Code installed and configured
- Active internet connection (required for SEC EDGAR data)

### Installing the Skill

1. Locate the `dcf-model.skill` file
2. Install using Claude Code's skill installation method:
   ```
   claude skill install /path/to/dcf-model.skill
   ```
3. Verify installation by running:
   ```
   claude skill list
   ```
   You should see `dcf-model` in your available skills.

### First-Time Setup

The skill fetches live data from SEC EDGAR. No API key is required, but ensure you have:
- Stable internet connection
- Permission to create Excel files in your working directory

### Optional: LibreOffice for Formula Recalculation

LibreOffice is optional but recommended. It enables automatic formula recalculation and error detection.

**Without LibreOffice:**
- Excel file is created with all formulas intact
- Excel recalculates formulas when you first open the file
- Works correctly, just requires Excel to do the calculation

**With LibreOffice:**
- Formulas are pre-calculated before delivery
- Errors (#REF!, #DIV/0!) are caught automatically
- File opens faster with values already visible

**Installing LibreOffice (macOS):**
```
brew install --cask libreoffice
```

**Installing LibreOffice (Windows):**
Download from https://www.libreoffice.org/download/download/

---

## 3. Quick Start

The simplest way to use the skill:

```
Create a DCF model for AAPL
```

### What Claude Will Ask You

1. **Model type** - Unlevered (WACC) or Levered (Equity)?
2. **Complexity** - 2-stage, 3-stage, or LBO-style?
3. **Projection period** - How many years to forecast?
4. **Terminal value method** - Perpetuity growth, exit multiple, or both?
5. **Your assumptions** - Growth rates, margins, WACC inputs, etc.

### What You Receive

An Excel workbook saved in a ticker-named directory: `[TICKER]/[TICKER]_DCF_Model.xlsx` containing:
- Historical financial data (3-5 years)
- Projected financial statements
- DCF valuation with implied share price
- Sensitivity analysis tables
- Clear color-coded inputs and formulas

The model will display a valuation summary including implied share price and upside/downside to current price.

---

## 4. The 5-Phase Workflow

### Phase 1: Configuration

You select the model parameters:

| Parameter | Options | Recommendation |
|-----------|---------|----------------|
| DCF Type | Unlevered (WACC), Levered (Equity) | Unlevered for most analyses |
| Complexity | 2-stage, 3-stage, LBO-style | 2-stage for mature companies |
| Projection Period | 5-10 years | 5 years is standard |
| Terminal Value | Perpetuity, Exit Multiple, Both | Both for cross-validation |
| Historical Years | 3-5 years | 5 years provides better context |

### Phase 2: Data Acquisition

The skill automatically fetches financial data from SEC EDGAR:
- Income statements
- Balance sheets
- Cash flow statements
- Key metrics (margins, growth rates, days outstanding)

If any data is missing (common for recent IPOs or foreign filers), you'll be prompted to provide it manually.

### Phase 3: Assumption Gathering

This is where you shape the model. Claude displays historical averages for context, then asks for your projections across 9 categories. See Section 5 for details.

**Important:** The skill never uses default assumptions. You must provide each input explicitly, ensuring the model reflects your investment thesis.

### Phase 4: Excel Construction

The skill builds an 8-tab workbook with:
- Integrated 3-statement model
- Proper formula linkages (no hardcoded numbers)
- Named ranges for key inputs
- Data validation and error checking
- Professional formatting

### Phase 5: Verification

Before delivery, the skill validates:
- Balance sheet balances (Assets = Liabilities + Equity)
- Terminal growth rate < WACC
- All required cells populated
- Formula errors resolved

You receive a valuation summary with implied share price and comparison to current trading price.

---

## 5. Required Assumptions

The skill collects assumptions across 9 categories. For each, you'll see historical values before entering projections.

### Revenue Assumptions

| Input | Description | Typical Range |
|-------|-------------|---------------|
| Revenue growth (Yr 1-5) | Year-over-year growth rates | Varies by company stage |
| Terminal growth | Long-term sustainable growth | 0-4% (cannot exceed GDP growth) |
| Segment breakdown | Optional revenue by product/geography | Company-specific |

**Where to find:** Company earnings calls, industry reports, consensus estimates on Bloomberg/FactSet.

### Cost Assumptions

| Input | Description | Typical Range |
|-------|-------------|---------------|
| Gross margin | Revenue minus COGS | Industry-dependent |
| R&D % of revenue | Research spending intensity | 0-25% |
| SG&A % of revenue | Sales, general, admin | 10-30% |
| Other OpEx | Miscellaneous operating costs | 0-5% |

**Where to find:** Historical financials, peer comparisons, management guidance.

### Working Capital

| Input | Description | Typical Range |
|-------|-------------|---------------|
| DSO | Days Sales Outstanding | 30-60 days |
| DIO | Days Inventory Outstanding | 30-90 days |
| DPO | Days Payables Outstanding | 30-60 days |

**Where to find:** Historical company metrics, peer comparisons. These drive the change in net working capital in your DCF.

### Capital Expenditure

| Input | Description | Typical Range |
|-------|-------------|---------------|
| CapEx % of revenue | Capital investment intensity | 2-15% |
| D&A % of PP&E | Depreciation rate | 5-15% |

**Where to find:** Historical CapEx ratios, management guidance on capital plans.

### Capital Structure (WACC Inputs)

| Input | Description | Typical Source |
|-------|-------------|----------------|
| Risk-free rate | 10-year Treasury yield | Treasury.gov, Bloomberg |
| Equity risk premium | Market return above risk-free | 5-6% (Damodaran, Duff & Phelps) |
| Beta (levered) | Stock volatility vs market | Bloomberg, Yahoo Finance, regression |
| Target D/E ratio | Long-term capital structure | Management guidance, peers |
| Pre-tax cost of debt | Interest rate on borrowings | Latest debt issuance, credit spreads |
| Marginal tax rate | Statutory tax rate | 21% US federal + state |

### Terminal Value

| Method | Input Required | Guidance |
|--------|----------------|----------|
| Perpetuity growth | Growth rate (0-4%) | Should not exceed long-term GDP |
| Exit multiple | EBITDA multiple | Based on comparable company trading multiples |

### Other Inputs

| Input | Description | Source |
|-------|-------------|--------|
| Shares outstanding | Fully diluted count | Latest 10-K/10-Q |
| Current stock price | Trading price | Yahoo Finance, Bloomberg |
| Cash balance | Excess cash | Balance sheet |
| Debt balance | Total debt outstanding | Balance sheet |

---

## 6. Understanding the Output

### Excel Workbook Tabs

| Tab | Purpose | What to Look For |
|-----|---------|------------------|
| **Cover** | Model identification | Company name, model date, disclaimer |
| **Summary** | Key outputs dashboard | Implied share price, upside/downside, mini sensitivity |
| **Assumptions** | All your inputs | Review for accuracy before sharing |
| **Historical** | Past performance | Income statement, balance sheet, cash flow (3-5 years) |
| **Projections** | Your forecast | Integrated 3-statement model |
| **DCF Valuation** | Core calculation | FCF build-up, discounting, terminal value |
| **Sensitivity** | What-if analysis | WACC vs Growth tables, scenario toggles |
| **Supporting** | Detailed schedules | D&A, debt, working capital breakdowns |

### Color Coding Conventions

The model uses consistent color coding:

- **Blue text** - Inputs you can change
- **Black text** - Formulas (do not overwrite)
- **Green text** - Links to other sheets
- **Yellow fill** - Key assumptions requiring attention
- **Gray fill** - Section headers

### Key Metrics to Focus On

1. **Implied share price** (Summary tab) - Compare to current trading price
2. **EV/EBITDA implied** - Cross-check against trading comps
3. **Terminal value % of EV** - Should typically be below 80%
4. **WACC** - Verify it matches your cost of capital expectations

### Using Sensitivity Tables

The Sensitivity tab shows how valuation changes with different assumptions:
- Rows vary WACC (typically +/- 1%)
- Columns vary terminal growth or exit multiple
- Find your base case at the intersection

### Toggling Scenarios

If you provided bull/base/bear scenarios, use the dropdown on the Assumptions tab to switch between them. All linked cells update automatically.

---

## 7. DCF Types Explained

### Unlevered FCF (WACC Method)

**Use when:** Standard valuation for most companies

**Approach:** Discount unlevered free cash flows at WACC, then subtract net debt to get equity value.

**Pros:** Separates operating performance from capital structure decisions. Easier to compare across companies.

### Levered FCF (Equity Method)

**Use when:** Stable capital structures, financial institutions, highly leveraged companies

**Approach:** Discount free cash flow to equity at cost of equity directly.

**Pros:** More intuitive for equity investors. Appropriate when capital structure is fixed (banks, utilities).

**Note:** Both methods should yield similar equity values if assumptions are consistent.

---

## 8. Model Complexity Options

### 2-Stage Model

- **Structure:** Explicit forecast period + terminal value
- **Best for:** Mature companies with stable growth
- **Simplicity:** Easiest to explain and defend

### 3-Stage Model

- **Structure:** High growth + transition + terminal value
- **Best for:** Growth companies expected to mature
- **Use case:** Tech companies, emerging market firms

### LBO-Style Model

- **Structure:** Detailed debt schedules, cash sweeps, leverage ratios
- **Best for:** Private equity analysis, leveraged situations
- **Complexity:** Includes debt tranches, prepayment logic, interest coverage tests

---

## 9. Troubleshooting

### "Company not found"

- Verify the ticker symbol is correct (use SEC EDGAR search to confirm)
- For foreign filers, try the CIK number instead
- Recent IPOs may not have sufficient filing history

### Missing SEC Data

- You'll be prompted to enter data manually
- Common for: recent IPOs, SPAC combinations, foreign private issuers
- Have the company's latest 10-K available

### "Terminal growth rate exceeds WACC"

- Reduce your terminal growth rate below your WACC
- Terminal growth should not exceed long-term GDP growth (2-4%)
- This constraint ensures mathematically valid terminal value

### Balance Sheet Doesn't Balance

- Review your working capital assumptions (DSO, DIO, DPO)
- Check that CapEx and D&A assumptions are reasonable
- Verify no manual overrides broke formula linkages

### Excel Opens with Errors

- Ensure you have Excel 2016 or later
- Enable macros if prompted (some features require them)
- Check that no cells reference external workbooks

### "LibreOffice isn't available"

This is informational, not an error. Your Excel file is complete and functional.
- Formulas are written correctly and will calculate when opened in Excel
- For automatic pre-calculation, install LibreOffice (see Installation section)
- No action required if you're opening the file in Excel

---

## 10. Tips for Better Models

**Ground assumptions in data:** Start with historical averages, then adjust based on your investment thesis. Departures from historical trends require justification.

**Cross-check implied multiples:** After running the DCF, verify the implied EV/EBITDA and P/E ratios are reasonable versus comparable companies.

**Watch terminal value contribution:** If terminal value exceeds 80% of enterprise value, your explicit forecast period may be too short or terminal assumptions too aggressive.

**Use sensitivity analysis:** Identify which 2-3 assumptions drive the most valuation change. Focus your research time there.

**Document your thesis:** The Assumptions tab serves as documentation. Add notes explaining key assumption choices for future reference.

**Iterate:** Your first pass is a draft. Refine assumptions as you learn more about the company and industry.
