from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

wb = Workbook()

BLUE = Font(color="0000FF")
GREEN = Font(color="008000")
BOLD = Font(bold=True)
YELLOW_FILL = PatternFill("solid", fgColor="FFFF00")
GRAY_FILL = PatternFill("solid", fgColor="D9D9D9")
LIGHT_BLUE_FILL = PatternFill("solid", fgColor="DCE6F1")

def set_col_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

# ============ COVER SHEET ============
cover = wb.active
cover.title = "Cover"
set_col_widths(cover, [5, 50, 30])

cover['B3'] = "DCF Valuation Model"
cover['B3'].font = Font(bold=True, size=24)
cover['B5'] = "International Business Machines Corporation (IBM)"
cover['B5'].font = Font(bold=True, size=18)
cover['B7'] = "Model Date:"
cover['C7'] = "January 2026"
cover['B8'] = "Model Type:"
cover['C8'] = "Unlevered DCF (WACC)"
cover['B9'] = "Projection Period:"
cover['C9'] = "5 Years (2025-2029)"
cover['B10'] = "Terminal Value:"
cover['C10'] = "Perpetuity Growth + Exit Multiple"
cover['B12'] = "Data Source:"
cover['C12'] = "SEC EDGAR (10-K filings)"
cover['B14'] = "DISCLAIMER"
cover['B14'].font = BOLD
cover['B15'] = "This model is for educational purposes only. Not investment advice."

# ============ ASSUMPTIONS SHEET ============
assumptions = wb.create_sheet("Assumptions")
set_col_widths(assumptions, [5, 35, 15, 12, 12, 12, 12, 12, 15])

assumptions['B2'] = "Model Assumptions"
assumptions['B2'].font = Font(bold=True, size=14)

assumptions['B4'] = "Revenue Growth"
assumptions['B4'].font = BOLD
assumptions['B4'].fill = GRAY_FILL
assumptions['C4'] = "2025E"
assumptions['D4'] = "2026E"
assumptions['E4'] = "2027E"
assumptions['F4'] = "2028E"
assumptions['G4'] = "2029E"

assumptions['B5'] = "Revenue Growth Rate"
assumptions['C5'] = 0.02
assumptions['D5'] = 0.02
assumptions['E5'] = 0.015
assumptions['F5'] = 0.015
assumptions['G5'] = 0.015
for c in ['C','D','E','F','G']:
    assumptions[f'{c}5'].font = BLUE
    assumptions[f'{c}5'].number_format = '0.0%'

assumptions['B7'] = "Margin Assumptions"
assumptions['B7'].font = BOLD
assumptions['B7'].fill = GRAY_FILL

assumptions['B8'] = "Target EBIT Margin"
assumptions['C8'] = 0.12
assumptions['C8'].font = BLUE
assumptions['C8'].number_format = '0.0%'

assumptions['B9'] = "Effective Tax Rate"
assumptions['C9'] = 0.15
assumptions['C9'].font = BLUE
assumptions['C9'].number_format = '0.0%'

assumptions['B11'] = "Capital Assumptions"
assumptions['B11'].font = BOLD
assumptions['B11'].fill = GRAY_FILL

assumptions['B12'] = "D&A (% of Revenue)"
assumptions['C12'] = 0.035
assumptions['C12'].font = BLUE
assumptions['C12'].number_format = '0.0%'

assumptions['B13'] = "CapEx (% of Revenue)"
assumptions['C13'] = 0.02
assumptions['C13'].font = BLUE
assumptions['C13'].number_format = '0.0%'

assumptions['B15'] = "Working Capital (Days)"
assumptions['B15'].font = BOLD
assumptions['B15'].fill = GRAY_FILL

assumptions['B16'] = "DSO"
assumptions['C16'] = 41
assumptions['C16'].font = BLUE

assumptions['B17'] = "DIO"
assumptions['C17'] = 18
assumptions['C17'].font = BLUE

assumptions['B18'] = "DPO"
assumptions['C18'] = 54
assumptions['C18'].font = BLUE

assumptions['B20'] = "WACC Inputs"
assumptions['B20'].font = BOLD
assumptions['B20'].fill = YELLOW_FILL

assumptions['B21'] = "Risk-Free Rate"
assumptions['C21'] = 0.045
assumptions['C21'].font = BLUE
assumptions['C21'].number_format = '0.0%'

assumptions['B22'] = "Equity Risk Premium"
assumptions['C22'] = 0.05
assumptions['C22'].font = BLUE
assumptions['C22'].number_format = '0.0%'

assumptions['B23'] = "Beta"
assumptions['C23'] = 0.9
assumptions['C23'].font = BLUE
assumptions['C23'].number_format = '0.00'

assumptions['B24'] = "Cost of Equity"
assumptions['C24'] = "=C21+C22*C23"
assumptions['C24'].number_format = '0.0%'

assumptions['B25'] = "Target D/E Ratio"
assumptions['C25'] = 1.2
assumptions['C25'].font = BLUE
assumptions['C25'].number_format = '0.0'

assumptions['B26'] = "Cost of Debt (Pre-tax)"
assumptions['C26'] = 0.05
assumptions['C26'].font = BLUE
assumptions['C26'].number_format = '0.0%'

assumptions['B27'] = "WACC"
assumptions['C27'] = "=(1/(1+C25))*C24+(C25/(1+C25))*C26*(1-C9)"
assumptions['C27'].number_format = '0.0%'

assumptions['B29'] = "Terminal Value"
assumptions['B29'].font = BOLD
assumptions['B29'].fill = GRAY_FILL

assumptions['B30'] = "Terminal Growth Rate"
assumptions['C30'] = 0.02
assumptions['C30'].font = BLUE
assumptions['C30'].number_format = '0.0%'

assumptions['B31'] = "Exit EV/EBITDA Multiple"
assumptions['C31'] = 10
assumptions['C31'].font = BLUE
assumptions['C31'].number_format = '0.0'

assumptions['B33'] = "Market Data"
assumptions['B33'].font = BOLD
assumptions['B33'].fill = GRAY_FILL

assumptions['B34'] = "Net Debt ($M)"
assumptions['C34'] = 42558
assumptions['C34'].font = BLUE
assumptions['C34'].number_format = '#,##0'

assumptions['B35'] = "Shares Outstanding (M)"
assumptions['C35'] = 935
assumptions['C35'].font = BLUE
assumptions['C35'].number_format = '#,##0'

assumptions['B36'] = "Current Share Price"
assumptions['C36'] = 306
assumptions['C36'].font = BLUE
assumptions['C36'].number_format = '$#,##0.00'

# ============ HISTORICAL SHEET ============
historical = wb.create_sheet("Historical")
set_col_widths(historical, [5, 30, 15, 15, 15, 15, 15])

historical['B2'] = "Historical Financials ($M)"
historical['B2'].font = Font(bold=True, size=14)

historical['C3'] = "2020"
historical['D3'] = "2021"
historical['E3'] = "2022"
historical['F3'] = "2023"
historical['G3'] = "2024"
for c in ['B','C','D','E','F','G']:
    historical[f'{c}3'].fill = GRAY_FILL
    historical[f'{c}3'].font = BOLD

hist_labels = ["Revenue", "Gross Profit", "EBIT", "Net Income", "",
               "Cash", "Accounts Receivable", "Inventory", "Accounts Payable", "Total Debt", "",
               "D&A", "CapEx"]
hist_data = [
    [55179, 57350, 60530, 61860, 62753],
    [27706, 30438, 32687, 34300, 35551],
    [5567, 6876, 5968, 8300, 7500],
    [5590, 5743, 1639, 7502, 6023],
    [None, None, None, None, None],
    [14288, 6650, 7886, 13068, 13947],
    [7132, 6470, 6541, 7214, 6804],
    [1839, 1649, 1552, 1161, 1289],
    [4908, 4273, 4051, 4132, 4032],
    [61514, 52884, 50139, 56269, 56505],
    [None, None, None, None, None],
    [2597, 2576, 2407, 2109, 2168],
    [2618, 963, 1346, 1245, 1048],
]

for i, (label, data) in enumerate(zip(hist_labels, hist_data), 4):
    historical[f'B{i}'] = label
    if data[0] is not None:
        for j, val in enumerate(data):
            col = ['C','D','E','F','G'][j]
            historical[f'{col}{i}'] = val
            historical[f'{col}{i}'].number_format = '#,##0'

# ============ PROJECTIONS SHEET ============
proj = wb.create_sheet("Projections")
set_col_widths(proj, [5, 30, 15, 15, 15, 15, 15, 15])

proj['B2'] = "Financial Projections ($M)"
proj['B2'].font = Font(bold=True, size=14)

proj['C3'] = "2024A"
proj['D3'] = "2025E"
proj['E3'] = "2026E"
proj['F3'] = "2027E"
proj['G3'] = "2028E"
proj['H3'] = "2029E"
for c in ['B','C','D','E','F','G','H']:
    proj[f'{c}3'].fill = GRAY_FILL
    proj[f'{c}3'].font = BOLD

proj['B5'] = "Revenue"
proj['C5'] = 62753
proj['D5'] = "=C5*(1+Assumptions!C5)"
proj['E5'] = "=D5*(1+Assumptions!D5)"
proj['F5'] = "=E5*(1+Assumptions!E5)"
proj['G5'] = "=F5*(1+Assumptions!F5)"
proj['H5'] = "=G5*(1+Assumptions!G5)"
for c in ['C','D','E','F','G','H']:
    proj[f'{c}5'].number_format = '#,##0'

proj['B6'] = "Growth %"
proj['C6'] = 0.014
proj['D6'] = "=Assumptions!C5"
proj['E6'] = "=Assumptions!D5"
proj['F6'] = "=Assumptions!E5"
proj['G6'] = "=Assumptions!F5"
proj['H6'] = "=Assumptions!G5"
for c in ['C','D','E','F','G','H']:
    proj[f'{c}6'].number_format = '0.0%'

proj['B8'] = "EBIT"
proj['C8'] = 7500
proj['D8'] = "=D5*Assumptions!$C$8"
proj['E8'] = "=E5*Assumptions!$C$8"
proj['F8'] = "=F5*Assumptions!$C$8"
proj['G8'] = "=G5*Assumptions!$C$8"
proj['H8'] = "=H5*Assumptions!$C$8"
for c in ['C','D','E','F','G','H']:
    proj[f'{c}8'].number_format = '#,##0'

proj['B9'] = "EBIT Margin"
proj['C9'] = "=C8/C5"
proj['D9'] = "=D8/D5"
proj['E9'] = "=E8/E5"
proj['F9'] = "=F8/F5"
proj['G9'] = "=G8/G5"
proj['H9'] = "=H8/H5"
for c in ['C','D','E','F','G','H']:
    proj[f'{c}9'].number_format = '0.0%'

proj['B11'] = "D&A"
proj['C11'] = 2168
proj['D11'] = "=D5*Assumptions!$C$12"
proj['E11'] = "=E5*Assumptions!$C$12"
proj['F11'] = "=F5*Assumptions!$C$12"
proj['G11'] = "=G5*Assumptions!$C$12"
proj['H11'] = "=H5*Assumptions!$C$12"
for c in ['C','D','E','F','G','H']:
    proj[f'{c}11'].number_format = '#,##0'

proj['B12'] = "EBITDA"
proj['C12'] = "=C8+C11"
proj['D12'] = "=D8+D11"
proj['E12'] = "=E8+E11"
proj['F12'] = "=F8+F11"
proj['G12'] = "=G8+G11"
proj['H12'] = "=H8+H11"
for c in ['C','D','E','F','G','H']:
    proj[f'{c}12'].number_format = '#,##0'

proj['B14'] = "Taxes"
proj['C14'] = "=C8*Assumptions!$C$9"
proj['D14'] = "=D8*Assumptions!$C$9"
proj['E14'] = "=E8*Assumptions!$C$9"
proj['F14'] = "=F8*Assumptions!$C$9"
proj['G14'] = "=G8*Assumptions!$C$9"
proj['H14'] = "=H8*Assumptions!$C$9"
for c in ['C','D','E','F','G','H']:
    proj[f'{c}14'].number_format = '#,##0'

proj['B15'] = "NOPAT"
proj['C15'] = "=C8-C14"
proj['D15'] = "=D8-D14"
proj['E15'] = "=E8-E14"
proj['F15'] = "=F8-F14"
proj['G15'] = "=G8-G14"
proj['H15'] = "=H8-H14"
for c in ['C','D','E','F','G','H']:
    proj[f'{c}15'].number_format = '#,##0'

proj['B17'] = "CapEx"
proj['C17'] = 1048
proj['D17'] = "=D5*Assumptions!$C$13"
proj['E17'] = "=E5*Assumptions!$C$13"
proj['F17'] = "=F5*Assumptions!$C$13"
proj['G17'] = "=G5*Assumptions!$C$13"
proj['H17'] = "=H5*Assumptions!$C$13"
for c in ['C','D','E','F','G','H']:
    proj[f'{c}17'].number_format = '#,##0'

proj['B19'] = "Accounts Receivable"
proj['C19'] = 6804
proj['D19'] = "=D5*Assumptions!$C$16/365"
proj['E19'] = "=E5*Assumptions!$C$16/365"
proj['F19'] = "=F5*Assumptions!$C$16/365"
proj['G19'] = "=G5*Assumptions!$C$16/365"
proj['H19'] = "=H5*Assumptions!$C$16/365"
for c in ['C','D','E','F','G','H']:
    proj[f'{c}19'].number_format = '#,##0'

proj['B20'] = "Inventory"
proj['C20'] = 1289
proj['D20'] = "=D5*Assumptions!$C$17/365*0.43"
proj['E20'] = "=E5*Assumptions!$C$17/365*0.43"
proj['F20'] = "=F5*Assumptions!$C$17/365*0.43"
proj['G20'] = "=G5*Assumptions!$C$17/365*0.43"
proj['H20'] = "=H5*Assumptions!$C$17/365*0.43"
for c in ['C','D','E','F','G','H']:
    proj[f'{c}20'].number_format = '#,##0'

proj['B21'] = "Accounts Payable"
proj['C21'] = 4032
proj['D21'] = "=D5*Assumptions!$C$18/365*0.43"
proj['E21'] = "=E5*Assumptions!$C$18/365*0.43"
proj['F21'] = "=F5*Assumptions!$C$18/365*0.43"
proj['G21'] = "=G5*Assumptions!$C$18/365*0.43"
proj['H21'] = "=H5*Assumptions!$C$18/365*0.43"
for c in ['C','D','E','F','G','H']:
    proj[f'{c}21'].number_format = '#,##0'

proj['B22'] = "Net Working Capital"
proj['C22'] = "=C19+C20-C21"
proj['D22'] = "=D19+D20-D21"
proj['E22'] = "=E19+E20-E21"
proj['F22'] = "=F19+F20-F21"
proj['G22'] = "=G19+G20-G21"
proj['H22'] = "=H19+H20-H21"
for c in ['C','D','E','F','G','H']:
    proj[f'{c}22'].number_format = '#,##0'

proj['B23'] = "Change in NWC"
proj['C23'] = 0
proj['D23'] = "=D22-C22"
proj['E23'] = "=E22-D22"
proj['F23'] = "=F22-E22"
proj['G23'] = "=G22-F22"
proj['H23'] = "=H22-G22"
for c in ['C','D','E','F','G','H']:
    proj[f'{c}23'].number_format = '#,##0'

# ============ DCF SHEET ============
dcf = wb.create_sheet("DCF")
set_col_widths(dcf, [5, 30, 15, 15, 15, 15, 15, 15])

dcf['B2'] = "Unlevered DCF Valuation ($M)"
dcf['B2'].font = Font(bold=True, size=14)

dcf['C3'] = "2024A"
dcf['D3'] = "2025E"
dcf['E3'] = "2026E"
dcf['F3'] = "2027E"
dcf['G3'] = "2028E"
dcf['H3'] = "2029E"
for c in ['B','C','D','E','F','G','H']:
    dcf[f'{c}3'].fill = GRAY_FILL
    dcf[f'{c}3'].font = BOLD

dcf['B5'] = "FCF Build-up"
dcf['B5'].font = BOLD
dcf['B5'].fill = LIGHT_BLUE_FILL

dcf['B6'] = "NOPAT"
dcf['D6'] = "=Projections!D15"
dcf['E6'] = "=Projections!E15"
dcf['F6'] = "=Projections!F15"
dcf['G6'] = "=Projections!G15"
dcf['H6'] = "=Projections!H15"
for c in ['D','E','F','G','H']:
    dcf[f'{c}6'].number_format = '#,##0'

dcf['B7'] = "(+) D&A"
dcf['D7'] = "=Projections!D11"
dcf['E7'] = "=Projections!E11"
dcf['F7'] = "=Projections!F11"
dcf['G7'] = "=Projections!G11"
dcf['H7'] = "=Projections!H11"
for c in ['D','E','F','G','H']:
    dcf[f'{c}7'].number_format = '#,##0'

dcf['B8'] = "(-) CapEx"
dcf['D8'] = "=-Projections!D17"
dcf['E8'] = "=-Projections!E17"
dcf['F8'] = "=-Projections!F17"
dcf['G8'] = "=-Projections!G17"
dcf['H8'] = "=-Projections!H17"
for c in ['D','E','F','G','H']:
    dcf[f'{c}8'].number_format = '#,##0'

dcf['B9'] = "(-) Chg in NWC"
dcf['D9'] = "=-Projections!D23"
dcf['E9'] = "=-Projections!E23"
dcf['F9'] = "=-Projections!F23"
dcf['G9'] = "=-Projections!G23"
dcf['H9'] = "=-Projections!H23"
for c in ['D','E','F','G','H']:
    dcf[f'{c}9'].number_format = '#,##0'

dcf['B10'] = "Unlevered FCF"
dcf['B10'].font = BOLD
dcf['D10'] = "=D6+D7+D8+D9"
dcf['E10'] = "=E6+E7+E8+E9"
dcf['F10'] = "=F6+F7+F8+F9"
dcf['G10'] = "=G6+G7+G8+G9"
dcf['H10'] = "=H6+H7+H8+H9"
for c in ['D','E','F','G','H']:
    dcf[f'{c}10'].number_format = '#,##0'
    dcf[f'{c}10'].font = BOLD

dcf['B12'] = "Discounting"
dcf['B12'].font = BOLD
dcf['B12'].fill = LIGHT_BLUE_FILL

dcf['B13'] = "Period"
dcf['D13'] = 0.5
dcf['E13'] = 1.5
dcf['F13'] = 2.5
dcf['G13'] = 3.5
dcf['H13'] = 4.5

dcf['B14'] = "Discount Factor"
dcf['D14'] = "=1/(1+Assumptions!$C$27)^D13"
dcf['E14'] = "=1/(1+Assumptions!$C$27)^E13"
dcf['F14'] = "=1/(1+Assumptions!$C$27)^F13"
dcf['G14'] = "=1/(1+Assumptions!$C$27)^G13"
dcf['H14'] = "=1/(1+Assumptions!$C$27)^H13"
for c in ['D','E','F','G','H']:
    dcf[f'{c}14'].number_format = '0.0000'

dcf['B15'] = "PV of FCF"
dcf['D15'] = "=D10*D14"
dcf['E15'] = "=E10*E14"
dcf['F15'] = "=F10*F14"
dcf['G15'] = "=G10*G14"
dcf['H15'] = "=H10*H14"
for c in ['D','E','F','G','H']:
    dcf[f'{c}15'].number_format = '#,##0'

dcf['B17'] = "Terminal Value"
dcf['B17'].font = BOLD
dcf['B17'].fill = YELLOW_FILL

dcf['B18'] = "Terminal FCF"
dcf['H18'] = "=H10"
dcf['H18'].number_format = '#,##0'

dcf['B19'] = "Terminal EBITDA"
dcf['H19'] = "=Projections!H12"
dcf['H19'].number_format = '#,##0'

dcf['B21'] = "TV (Perpetuity)"
dcf['H21'] = "=H18*(1+Assumptions!C30)/(Assumptions!C27-Assumptions!C30)"
dcf['H21'].number_format = '#,##0'

dcf['B22'] = "TV (Exit Multiple)"
dcf['H22'] = "=H19*Assumptions!C31"
dcf['H22'].number_format = '#,##0'

dcf['B23'] = "Selected TV (Avg)"
dcf['H23'] = "=(H21+H22)/2"
dcf['H23'].number_format = '#,##0'
dcf['H23'].font = BOLD

dcf['B24'] = "PV of TV"
dcf['H24'] = "=H23*H14"
dcf['H24'].number_format = '#,##0'

dcf['B26'] = "Valuation"
dcf['B26'].font = BOLD
dcf['B26'].fill = GRAY_FILL

dcf['B27'] = "Sum PV of FCF"
dcf['H27'] = "=SUM(D15:H15)"
dcf['H27'].number_format = '#,##0'

dcf['B28'] = "PV of TV"
dcf['H28'] = "=H24"
dcf['H28'].number_format = '#,##0'

dcf['B29'] = "Enterprise Value"
dcf['H29'] = "=H27+H28"
dcf['H29'].number_format = '#,##0'
dcf['H29'].font = BOLD

dcf['B30'] = "Less: Net Debt"
dcf['H30'] = "=Assumptions!C34"
dcf['H30'].number_format = '#,##0'

dcf['B31'] = "Equity Value"
dcf['H31'] = "=H29-H30"
dcf['H31'].number_format = '#,##0'
dcf['H31'].font = BOLD

dcf['B32'] = "Shares (M)"
dcf['H32'] = "=Assumptions!C35"
dcf['H32'].number_format = '#,##0'

dcf['B33'] = "Implied Price"
dcf['H33'] = "=H31/H32"
dcf['H33'].number_format = '$#,##0.00'
dcf['H33'].font = BOLD

# ============ SUMMARY SHEET ============
summary = wb.create_sheet("Summary")
set_col_widths(summary, [5, 30, 18, 18])

summary['B2'] = "IBM DCF Valuation Summary"
summary['B2'].font = Font(bold=True, size=16)

summary['B4'] = "Valuation Output"
summary['B4'].font = BOLD
summary['B4'].fill = GRAY_FILL

summary['B5'] = "Enterprise Value"
summary['C5'] = "=DCF!H29"
summary['C5'].number_format = '$#,##0'

summary['B6'] = "Less: Net Debt"
summary['C6'] = "=Assumptions!C34"
summary['C6'].number_format = '$#,##0'

summary['B7'] = "Equity Value"
summary['C7'] = "=C5-C6"
summary['C7'].number_format = '$#,##0'

summary['B8'] = "Shares Outstanding (M)"
summary['C8'] = "=Assumptions!C35"
summary['C8'].number_format = '#,##0'

summary['B9'] = "Implied Share Price"
summary['C9'] = "=C7/C8"
summary['C9'].number_format = '$#,##0.00'
summary['C9'].font = BOLD

summary['B11'] = "Current Share Price"
summary['C11'] = "=Assumptions!C36"
summary['C11'].number_format = '$#,##0.00'

summary['B12'] = "Upside / (Downside)"
summary['C12'] = "=(C9-C11)/C11"
summary['C12'].number_format = '0.0%'

summary['B14'] = "Key Assumptions"
summary['B14'].font = BOLD
summary['B14'].fill = GRAY_FILL

summary['B15'] = "WACC"
summary['C15'] = "=Assumptions!C27"
summary['C15'].number_format = '0.0%'

summary['B16'] = "Terminal Growth"
summary['C16'] = "=Assumptions!C30"
summary['C16'].number_format = '0.0%'

summary['B17'] = "Exit Multiple"
summary['C17'] = "=Assumptions!C31"
summary['C17'].number_format = '0.0x'

summary['B19'] = "Terminal Value Analysis"
summary['B19'].font = BOLD
summary['B19'].fill = GRAY_FILL

summary['B20'] = "TV (Perpetuity)"
summary['C20'] = "=DCF!H21"
summary['C20'].number_format = '$#,##0'

summary['B21'] = "TV (Exit Multiple)"
summary['C21'] = "=DCF!H22"
summary['C21'].number_format = '$#,##0'

summary['B22'] = "TV as % of EV"
summary['C22'] = "=DCF!H23/C5"
summary['C22'].number_format = '0.0%'

# ============ SENSITIVITY SHEET ============
sens = wb.create_sheet("Sensitivity")
set_col_widths(sens, [5, 15, 12, 12, 12, 12, 12])

sens['B2'] = "Sensitivity: WACC vs Terminal Growth"
sens['B2'].font = Font(bold=True, size=14)

sens['B4'] = "Price"
sens['B4'].fill = YELLOW_FILL
sens['C4'] = "1.5%"
sens['D4'] = "1.75%"
sens['E4'] = "2.0%"
sens['F4'] = "2.25%"
sens['G4'] = "2.5%"
for c in ['C','D','E','F','G']:
    sens[f'{c}4'].fill = LIGHT_BLUE_FILL

wacc_labels = ["7.5%", "8.0%", "8.5%", "9.0%", "9.5%"]
wacc_vals = [0.075, 0.08, 0.085, 0.09, 0.095]
g_vals = [0.015, 0.0175, 0.02, 0.0225, 0.025]

base_fcf = 7500
base_ebitda = 9700
net_debt = 42558
shares = 935

for i, (label, wacc) in enumerate(zip(wacc_labels, wacc_vals), 5):
    sens[f'B{i}'] = label
    sens[f'B{i}'].fill = LIGHT_BLUE_FILL
    for j, g in enumerate(g_vals):
        col = ['C','D','E','F','G'][j]
        tv_perp = base_fcf * (1 + g) / (wacc - g)
        tv_mult = base_ebitda * 10
        tv = (tv_perp + tv_mult) / 2
        pv_fcf = sum([base_fcf / (1 + wacc) ** (t + 0.5) for t in range(5)])
        pv_tv = tv / (1 + wacc) ** 4.5
        ev = pv_fcf + pv_tv
        equity = ev - net_debt
        price = equity / shares
        sens[f'{col}{i}'] = round(price, 2)
        sens[f'{col}{i}'].number_format = '$#,##0.00'

# Reorder sheets
wb._sheets = [wb['Cover'], wb['Summary'], wb['Assumptions'], wb['Historical'], wb['Projections'], wb['DCF'], wb['Sensitivity']]

wb.save('/Users/sampich/Projects/finskills/dcf-model/IBM_DCF_Model.xlsx')
print("Model saved successfully")
