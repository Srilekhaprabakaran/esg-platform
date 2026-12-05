from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

wb = Workbook()
bold = Font(bold=True)
head_fill = PatternFill("solid", fgColor="D9E1F2")
SRC = "wipro_brsr.pdf"

def sheet(ws, title, header, rows):
    ws.merge_cells("A1:E1")                      # merged title cell
    ws["A1"] = title
    ws["A1"].font = Font(bold=True, size=13)
    ws["A1"].alignment = Alignment(horizontal="center")
    for col, h in enumerate(header, start=1):
        c = ws.cell(row=3, column=col, value=h)
        c.font = bold
        c.fill = head_fill
    for r, row in enumerate(rows, start=4):
        for col, v in enumerate(row, start=1):
            ws.cell(row=r, column=col, value=v)
    for col, w in zip("ABCDE", (46, 18, 16, 14, 40)):
        ws.column_dimensions[col].width = w

HDR = ["Parameter", "FY 2024-25", "Unit", "FY 2023-24", "Source"]

# 1. Energy (PDF p.28, printed p.506)
ws = wb.active
ws.title = "Energy"
sheet(ws, "Wipro - Energy consumption (BRSR Principle 6, E-1)", HDR, [
    ["Electricity from renewable sources", 588140791.6, "MJ", 520487233, SRC + " p.28"],
    ["Other renewable energy", 10261544.03, "MJ", 10669718, SRC + " p.28"],
    ["Electricity from non-renewable sources", 116279477, "MJ", 162967923, SRC + " p.28"],
    ["Fuel from non-renewable sources", 41493714.70, "MJ", 37928403, SRC + " p.28"],
    ["Total energy consumed (formula)", "=SUM(B4:B7)", "MJ", "=SUM(D4:D7)", "calculated"],
    ["Total energy in kWh (formula)", "=B8/3.6", "kWh", "=D8/3.6", "calculated: 1 kWh = 3.6 MJ"],
])

# 2. Emissions (PDF p.31 printed 509, Scope 3 p.34 printed 512)
ws = wb.create_sheet("Emissions")
sheet(ws, "Wipro - GHG emissions (BRSR Principle 6)", HDR, [
    ["Scope 1 emissions", 8046, "tCO2e", 6515.4, SRC + " p.31"],
    ["Scope 2 emissions", 23416, "tCO2e", 32412.51, SRC + " p.31"],
    ["Scope 1 + Scope 2 (formula)", "=B4+B5", "tCO2e", "=D4+D5", "calculated"],
    ["Scope 3 emissions", 188224, "tCO2e", 172188, SRC + " p.34"],
    ["Total Scope 1+2+3 (formula)", "=B6+B7", "tCO2e", "=D6+D7", "calculated"],
])

# 3. Water (PDF p.29, printed p.507)
ws = wb.create_sheet("Water")
sheet(ws, "Wipro - Water (BRSR Principle 6, E-3)", HDR, [
    ["Groundwater withdrawal", 16342, "kL", 37749, SRC + " p.29"],
    ["Third party water withdrawal", 1292138, "kL", 996070, SRC + " p.29"],
    ["Total water withdrawal (formula)", "=B4+B5", "kL", "=D4+D5", "calculated"],
    ["Total water consumption", 1307531, "kL", 1033262, SRC + " p.29"],
])

# 4. Waste (PDF p.32, printed p.510)
ws = wb.create_sheet("Waste")
sheet(ws, "Wipro - Waste generated (BRSR Principle 6, E-9)", HDR, [
    ["Plastic waste", 97, "tonnes", 77, SRC + " p.32"],
    ["E-waste", 171, "tonnes", 363, SRC + " p.32"],
    ["Bio-medical waste", 4, "tonnes", 3, SRC + " p.32"],
    ["Construction and demolition waste", 8888, "tonnes", 2240, SRC + " p.32"],
    ["Battery waste", 159, "tonnes", 130, SRC + " p.32"],
    ["Other hazardous waste", 28, "tonnes", 29, SRC + " p.32"],
    ["Other non-hazardous waste", 4193, "tonnes", 3071, SRC + " p.32"],
    ["Total waste (formula)", "=SUM(B4:B10)", "tonnes", "=SUM(D4:D10)", "calculated"],
])

# 5. Workforce (PDF p.4, printed p.482)
ws = wb.create_sheet("Workforce")
sheet(ws, "Wipro - Employees (BRSR Section A)", HDR, [
    ["Permanent employees - male", 141613, "persons", "", SRC + " p.4"],
    ["Permanent employees - female", 83666, "persons", "", SRC + " p.4"],
    ["Permanent employees - others", 27, "persons", "", SRC + " p.4"],
    ["Total permanent employees (formula)", "=SUM(B4:B6)", "persons", "", "calculated"],
    ["Female share of permanent (formula)", "=B5/B7", "ratio", "", "calculated"],
])

# 6. Hidden TEST sheet - estimate that conflicts with the published Scope 2
ws = wb.create_sheet("Draft_Estimates")
sheet(ws, "TEST DATA - internal draft estimate (intentionally differs from published)", HDR, [
    ["Scope 2 emissions (ESTIMATED draft)", 24100, "tCO2e", "", "test data for conflict detection"],
])
ws.sheet_state = "hidden"

wb.save("data/excel/wipro_esg_workbook.xlsx")
print("Created: data/excel/wipro_esg_workbook.xlsx")
print("Sheets:", wb.sheetnames)