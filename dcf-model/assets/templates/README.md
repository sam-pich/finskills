# DCF Model Templates

Pre-formatted Excel templates for consistent DCF model generation.

## Template: `dcf_template.xlsx`

A universal template supporting both Unlevered and Levered DCF models.

### Structure

| Tab | Purpose |
|-----|---------|
| Cover | Company identification, model type, disclaimer |
| Summary | Valuation dashboard, football field chart |
| Assumptions | All model inputs (blue formatting, dropdowns) |
| Historical | 10-year capacity (columns C-L) |
| Projections | 15-year capacity (columns C-Q) + terminal |
| DCF Valuation | Both Unlevered/Levered sections (conditional) |
| Sensitivity | 2-variable data tables pre-configured |
| Supporting | D&A, debt, working capital schedules |

### Cell Categories

| Category | Format | Populated By |
|----------|--------|--------------|
| User Input | Blue font | User or defaults |
| Data Input | Blue font, yellow fill | `populate_template.py` |
| Formula | Black font | Pre-existing in template |
| Link | Green font | Pre-existing in template |
| Config | Hidden | `populate_template.py` |

### Variable-Length Handling

The template is built for maximum capacity:
- **Historical**: 10 years (columns C-L)
- **Projections**: 15 years (columns C-Q) + terminal column

When fewer years are used, `populate_template.py` hides unused columns.

## Usage

```bash
# Validate template structure
python3 scripts/validate_template.py assets/templates/dcf_template.xlsx

# Populate template with company data
python3 scripts/populate_template.py \
  --template assets/templates/dcf_template.xlsx \
  --output TICKER/TICKER_DCF_Model.xlsx \
  --dcf-type Unlevered \
  --historical 5 \
  --projections 5 \
  --data TICKER_parsed_financials.json \
  --assumptions TICKER_assumptions.json \
  --market TICKER_market_data.json
```

## Versioning

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2025-01-18 | Initial template |

### Versioning Policy

- **Major**: Breaking changes to structure or cell locations
- **Minor**: New features, additional named ranges
- **Patch**: Bug fixes, formatting corrections

### Archiving

When updating templates, archive the previous version:
```
dcf_template.xlsx           # Active (v1.1.0)
dcf_template_v1.0.0.xlsx    # Archived
```

## Source of Truth

- **Template (.xlsx)**: Source of truth for Excel structure, formulas, formatting
- **Schema (.json)**: Validation contract, population mapping, documentation

The template contains all formulas pre-built. The schema (`dcf_structure.json`) defines:
1. What cells exist and their purpose
2. `population_map`: Which cells to fill with data
3. `config_cells`: Control cells for conditional display

## Creating/Updating the Template

To create or update the template:

1. **Start from existing model** (e.g., `IBM_DCF_Model.xlsx`)
2. **Clear company-specific data** (keep formulas)
3. **Expand capacity**:
   - Historical: 10 year columns
   - Projections: 15 year columns + terminal
4. **Add conditional sections** for Levered FCF
5. **Configure control cells** in hidden Config tab
6. **Validate**: `python3 scripts/validate_template.py`
7. **Update version** in this README

Alternatively, run `python3 scripts/create_template.py` to generate programmatically.
