#!/usr/bin/env python3
"""
Validate DCF Template

Validate that a DCF template matches the expected schema structure.
Checks for required tabs, named ranges, data validation, and cell structure.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

try:
    from openpyxl import load_workbook
    from openpyxl.utils import get_column_letter
except ImportError:
    print("Error: openpyxl is required. Install with: pip install openpyxl")
    sys.exit(1)


class ValidationError:
    """Represents a validation error."""

    def __init__(self, category: str, message: str, severity: str = "error"):
        self.category = category
        self.message = message
        self.severity = severity  # "error", "warning", "info"

    def __str__(self):
        icon = {"error": "[X]", "warning": "[!]", "info": "[i]"}[self.severity]
        return f"{icon} {self.category}: {self.message}"


class TemplateValidator:
    """Validates DCF Excel templates against schema."""

    REQUIRED_TABS = [
        "Cover",
        "Summary",
        "Assumptions",
        "Historical",
        "Projections",
        "DCF Valuation",
        "Sensitivity",
        "Supporting",
    ]

    REQUIRED_NAMED_RANGES = [
        "WACC",
        "TaxRate",
        "TerminalGrowth",
        "ExitMultiple",
        "Shares",
    ]

    # Cells that should be empty (for data population)
    DATA_CELLS = {
        "Cover": ["B4", "B5", "B10"],  # Company name, ticker, date
        "Assumptions": ["C87"],  # Current price
    }

    # Cells that should have formulas
    FORMULA_CELLS = {
        "Assumptions": {
            "C64": "cost_of_equity",  # =C61+C63*C62
            "C69": "after_tax_debt",  # =C67*(1-C68)
            "C73": "wacc",  # =C71*C64+C72*C69
        },
    }

    def __init__(self, template_path: str, schema_path: Optional[str] = None):
        self.template_path = template_path
        self.schema_path = schema_path
        self.errors: list[ValidationError] = []
        self.wb = None
        self.schema = None

    def load_template(self) -> bool:
        """Load the Excel template."""
        try:
            self.wb = load_workbook(self.template_path)
            return True
        except Exception as e:
            self.errors.append(
                ValidationError("Load", f"Failed to load template: {e}")
            )
            return False

    def load_schema(self) -> bool:
        """Load the JSON schema if provided."""
        if not self.schema_path:
            return True
        try:
            with open(self.schema_path, 'r') as f:
                self.schema = json.load(f)
            return True
        except Exception as e:
            self.errors.append(
                ValidationError("Schema", f"Failed to load schema: {e}", "warning")
            )
            return False

    def validate_tabs(self):
        """Validate all required tabs exist."""
        sheet_names = self.wb.sheetnames
        for tab in self.REQUIRED_TABS:
            if tab not in sheet_names:
                self.errors.append(
                    ValidationError("Tabs", f"Missing required tab: {tab}")
                )
            else:
                self.errors.append(
                    ValidationError("Tabs", f"Found tab: {tab}", "info")
                )

    def validate_named_ranges(self):
        """Validate all required named ranges exist."""
        defined_names = list(self.wb.defined_names.keys())
        for name in self.REQUIRED_NAMED_RANGES:
            if name not in defined_names:
                self.errors.append(
                    ValidationError("Named Ranges", f"Missing named range: {name}")
                )
            else:
                self.errors.append(
                    ValidationError("Named Ranges", f"Found named range: {name}", "info")
                )

    def validate_data_cells_empty(self):
        """Validate that data population cells are empty or placeholder."""
        for tab, cells in self.DATA_CELLS.items():
            if tab not in self.wb.sheetnames:
                continue
            ws = self.wb[tab]
            for cell in cells:
                value = ws[cell].value
                if value and not str(value).startswith('{'):
                    # Allow placeholder patterns like {company_name}
                    self.errors.append(
                        ValidationError(
                            "Data Cells",
                            f"{tab}!{cell} should be empty for population, found: {value}",
                            "warning"
                        )
                    )

    def validate_formula_cells(self):
        """Validate that formula cells contain formulas."""
        for tab, cells in self.FORMULA_CELLS.items():
            if tab not in self.wb.sheetnames:
                continue
            ws = self.wb[tab]
            for cell, description in cells.items():
                cell_obj = ws[cell]
                if cell_obj.value is None:
                    self.errors.append(
                        ValidationError(
                            "Formulas",
                            f"{tab}!{cell} ({description}) is empty, expected formula"
                        )
                    )
                elif not str(cell_obj.value).startswith('='):
                    self.errors.append(
                        ValidationError(
                            "Formulas",
                            f"{tab}!{cell} ({description}) has value, expected formula",
                            "warning"
                        )
                    )
                else:
                    self.errors.append(
                        ValidationError(
                            "Formulas",
                            f"{tab}!{cell} ({description}) has formula",
                            "info"
                        )
                    )

    def validate_data_validation(self):
        """Check for data validation dropdowns on key cells."""
        if 'Assumptions' not in self.wb.sheetnames:
            return
        assumptions_ws = self.wb['Assumptions']

        # Check for data validation on config cells
        if assumptions_ws.data_validations:
            for dv in assumptions_ws.data_validations.dataValidation:
                self.errors.append(
                    ValidationError(
                        "Data Validation",
                        f"Found validation: {dv.sqref}",
                        "info"
                    )
                )

    def validate_column_capacity(self):
        """Validate historical/projection tabs have sufficient columns."""
        # Check Historical tab has columns for 10 years (C-L)
        if 'Historical' in self.wb.sheetnames:
            historical_ws = self.wb['Historical']
            # Check if column L (12th column) header row has content
            if historical_ws['L3'].value is None:
                self.errors.append(
                    ValidationError(
                        "Capacity",
                        "Historical tab may not have 10-year capacity (column L empty)",
                        "warning"
                    )
                )

        # Check Projections tab has columns for 15 years (C-Q)
        if 'Projections' in self.wb.sheetnames:
            projections_ws = self.wb['Projections']
            if projections_ws['Q3'].value is None:
                self.errors.append(
                    ValidationError(
                        "Capacity",
                        "Projections tab may not have 15-year capacity (column Q empty)",
                        "warning"
                    )
                )

    def validate_chart_exists(self):
        """Validate the football field chart exists in Summary tab."""
        if 'Summary' not in self.wb.sheetnames:
            return
        summary_ws = self.wb['Summary']

        chart_count = len(summary_ws._charts)
        if chart_count == 0:
            self.errors.append(
                ValidationError(
                    "Charts",
                    "No charts found in Summary tab (expected football field chart)",
                    "warning"
                )
            )
        else:
            self.errors.append(
                ValidationError(
                    "Charts",
                    f"Found {chart_count} chart(s) in Summary tab",
                    "info"
                )
            )

    def validate_no_formula_errors(self):
        """Check for formula error values (#REF!, #DIV/0!, etc.)."""
        error_values = ['#REF!', '#DIV/0!', '#VALUE!', '#NAME?', '#N/A', '#NULL!']
        for sheet_name in self.wb.sheetnames:
            ws = self.wb[sheet_name]
            for row in ws.iter_rows():
                for cell in row:
                    if cell.value in error_values:
                        self.errors.append(
                            ValidationError(
                                "Formula Errors",
                                f"{sheet_name}!{cell.coordinate} contains {cell.value}"
                            )
                        )

    def validate(self) -> bool:
        """Run all validations and return success status."""
        if not self.load_template():
            return False

        self.load_schema()

        # Run validations
        self.validate_tabs()
        self.validate_named_ranges()
        self.validate_data_cells_empty()
        self.validate_formula_cells()
        self.validate_data_validation()
        self.validate_column_capacity()
        self.validate_chart_exists()
        self.validate_no_formula_errors()

        return not any(e.severity == "error" for e in self.errors)

    def print_report(self):
        """Print validation report."""
        print(f"\nValidation Report: {self.template_path}")
        print("=" * 60)

        errors = [e for e in self.errors if e.severity == "error"]
        warnings = [e for e in self.errors if e.severity == "warning"]
        info = [e for e in self.errors if e.severity == "info"]

        if errors:
            print(f"\nErrors ({len(errors)}):")
            for e in errors:
                print(f"  {e}")

        if warnings:
            print(f"\nWarnings ({len(warnings)}):")
            for e in warnings:
                print(f"  {e}")

        if info and len(sys.argv) > 1 and '--verbose' in sys.argv:
            print(f"\nInfo ({len(info)}):")
            for e in info:
                print(f"  {e}")

        print("\n" + "=" * 60)
        if errors:
            print(f"FAILED: {len(errors)} error(s), {len(warnings)} warning(s)")
        else:
            print(f"PASSED: {len(warnings)} warning(s)")


def main():
    parser = argparse.ArgumentParser(
        description='Validate DCF template against schema'
    )
    parser.add_argument('template', help='Path to dcf_template.xlsx')
    parser.add_argument('--schema', help='Path to dcf_structure.json (optional)')
    parser.add_argument('--verbose', '-v', action='store_true', help='Show info messages')

    args = parser.parse_args()

    if not Path(args.template).exists():
        print(f"Error: Template not found: {args.template}")
        sys.exit(1)

    validator = TemplateValidator(args.template, args.schema)
    success = validator.validate()
    validator.print_report()

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
