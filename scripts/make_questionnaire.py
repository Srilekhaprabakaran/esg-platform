import csv
import os
import random

from openpyxl import Workbook
from openpyxl.styles import Font

random.seed(7)
os.makedirs("data/questionnaire", exist_ok=True)

# (metric_key, topic, phrasing for sheet 1, phrasing for sheet 2, phrasing for sheet 3)
METRICS = [
    ("energy_total", "Energy", "total energy consumed (MJ)", "overall energy consumption", "how much energy your organisation used in total"),
    ("energy_renew_elec", "Energy", "electricity consumed from renewable sources (MJ)", "renewable electricity use", "how much of your electricity came from renewables"),
    ("energy_nonrenew_elec", "Energy", "electricity consumed from non-renewable sources (MJ)", "grid and fossil electricity use", "how much electricity came from non-renewable sources"),
    ("energy_fuel", "Energy", "total fuel consumption from non-renewable sources (MJ)", "fossil fuel consumption", "how much fuel you burned"),
    ("energy_intensity_area", "Energy", "energy intensity per square metre (kWh per sq mt)", "energy use per unit of floor area", "your energy use per square metre of floor space"),
    ("scope1", "Emissions", "total Scope 1 emissions (tCO2e)", "direct greenhouse gas emissions", "your direct emissions from fuel and owned sources"),
    ("scope2", "Emissions", "total Scope 2 emissions (tCO2e)", "indirect emissions from purchased electricity", "your emissions from purchased electricity"),
    ("scope3", "Emissions", "total Scope 3 emissions (tCO2e)", "value chain greenhouse gas emissions", "your emissions from the wider value chain"),
    ("ghg_intensity_area", "Emissions", "Scope 1 and 2 emission intensity (kgCO2 per sq m)", "emissions intensity per floor area", "your Scope 1 and 2 emissions per square metre"),
    ("nox", "Emissions", "NOx emissions (tonnes)", "nitrogen oxide air emissions", "how much nitrogen oxide you emitted"),
    ("sox", "Emissions", "SOx emissions (tonnes)", "sulphur oxide air emissions", "how much sulphur oxide you emitted"),
    ("pm", "Emissions", "particulate matter emissions (tonnes)", "particulate air emissions", "how much particulate matter you emitted"),
    ("water_withdrawal", "Water", "total water withdrawal (kL)", "total volume of water withdrawn", "how much water you withdrew in total"),
    ("water_consumption", "Water", "total water consumption (kL)", "total volume of water consumed", "how much water you consumed"),
    ("water_ground", "Water", "groundwater withdrawal (kL)", "water drawn from groundwater", "how much groundwater you used"),
    ("water_thirdparty", "Water", "third party water withdrawal (kL)", "water purchased from third parties", "how much water you bought from external suppliers"),
    ("water_discharge", "Water", "total water discharged (kL)", "total effluent volume discharged", "how much water you discharged"),
    ("water_intensity_pp", "Water", "water intensity (litres per person per day)", "water use per person per day", "your water use per person per day"),
    ("waste_total", "Waste", "total waste generated (metric tonnes)", "total weight of waste generated", "how much waste you produced in total"),
    ("waste_plastic", "Waste", "plastic waste generated (metric tonnes)", "plastic waste volume", "how much plastic waste you produced"),
    ("waste_ewaste", "Waste", "e-waste generated (metric tonnes)", "electronic waste volume", "how much electronic waste you produced"),
    ("waste_hazard", "Waste", "other hazardous waste generated (metric tonnes)", "hazardous waste volume", "how much hazardous waste you produced"),
    ("waste_cd", "Waste", "construction and demolition waste (metric tonnes)", "construction and demolition debris", "how much construction and demolition waste you produced"),
    ("waste_recycled", "Waste", "waste recycled (metric tonnes)", "waste diverted through recycling", "how much of your waste was recycled"),
    ("waste_landfill", "Waste", "waste sent to landfill (metric tonnes)", "waste disposed by landfilling", "how much waste went to landfill"),
    ("emp_perm_total", "Workforce", "number of permanent employees", "permanent headcount", "how many permanent staff you employ"),
    ("emp_perm_female", "Workforce", "number of permanent female employees", "women in the permanent workforce", "how many permanent staff are women"),
    ("emp_total", "Workforce", "total employees including other than permanent", "total workforce headcount", "your total number of employees including contractors"),
    ("emp_disabled", "Workforce", "number of differently abled employees", "employees with disabilities", "how many employees have a disability"),
    ("board_women", "Workforce", "number of women on the Board of Directors", "female board members", "how many women sit on your board"),
    ("turnover_rate", "Workforce", "employee turnover rate (%)", "annual attrition rate", "your staff attrition rate"),
    ("training_skill", "Workforce", "permanent employees trained on skill upgradation (%)", "skills training coverage", "what share of staff received skills training"),
    ("training_hs", "Workforce", "permanent employees trained on health and safety (%)", "safety training coverage", "what share of staff received health and safety training"),
    ("wellbeing_spend", "Workforce", "well-being spend as a percentage of revenue", "employee wellbeing expenditure ratio", "what share of revenue you spend on employee wellbeing"),
    ("ltifr", "Safety", "lost time injury frequency rate", "LTIFR per million person-hours", "your lost time injury frequency rate"),
    ("injuries_recordable", "Safety", "total recordable work-related injuries", "count of recordable injuries", "how many recordable injuries occurred"),
    ("fatalities", "Safety", "number of work-related fatalities", "workplace deaths", "how many fatalities occurred at work"),
    ("complaints_wc", "Safety", "complaints on working conditions filed", "working-condition grievances", "how many working-condition complaints were filed"),
    ("complaints_hs", "Safety", "complaints on health and safety filed", "health and safety grievances", "how many health and safety complaints were filed"),
    ("posh_complaints", "Human rights", "sexual harassment complaints filed", "harassment grievances received", "how many sexual harassment complaints you received"),
    ("discrim_complaints", "Human rights", "discrimination at workplace complaints filed", "discrimination grievances received", "how many discrimination complaints you received"),
    ("hr_training", "Human rights", "employees trained on human rights (%)", "human rights training coverage", "what share of staff received human rights training"),
    ("wages_female", "Human rights", "gross wages paid to females as a % of total wages", "female share of wages paid", "what share of wages went to women"),
    ("min_wage_equal", "Human rights", "permanent employees paid equal to minimum wage (%)", "staff paid at minimum wage", "what share of staff earn exactly the minimum wage"),
    ("shareholder_complaints", "Governance", "shareholder complaints received", "investor grievances received", "how many shareholder complaints you received"),
    ("cobc_training", "Governance", "employees trained on the Code of Business Conduct (%)", "ethics code training coverage", "what share of staff completed ethics training"),
    ("days_payable", "Governance", "number of days of accounts payable", "payables days", "your average days to pay suppliers"),
    ("rpt_purchases", "Governance", "purchases from related parties as a % of total purchases", "related-party purchase share", "what share of purchases were from related parties"),
    ("customer_complaints", "Governance", "complaints received from customers", "customer grievances received", "how many customer complaints you received"),
    ("msme_sourcing", "Community", "inputs sourced directly from MSMEs (%)", "share of procurement from small producers", "what share of purchases came from small businesses"),
    ("india_sourcing", "Community", "inputs sourced directly from within India (%)", "share of domestic procurement", "what share of purchases came from within India"),
    ("jobs_metro", "Community", "wage cost share in metropolitan areas (%)", "job creation in metros", "what share of wages went to metropolitan staff"),
    ("rd_investment", "Community", "R&D spend on environmental and social technologies (%)", "R&D share for sustainability", "what share of R&D went to sustainability technology"),
    ("capex_green", "Community", "capex on green infrastructure (%)", "green capital expenditure share", "what share of capex went to green infrastructure"),
]

YEARS = [
    ("2024-25", "31 March 2025", "the latest financial year"),
    ("2023-24", "31 March 2024", "the financial year before that"),
]

rows1, rows2, rows3 = [], [], []
for key, topic, n1, n2, n3 in METRICS:
    for fy, date, rel in YEARS:
        rows1.append((topic, f"Provide the {n1} for FY {fy}.", key, fy))
        rows2.append((topic, f"Report the {n2} for the reporting period ending {date}.", key, fy))
        rows3.append((topic, f"Please tell us {n3} during {rel}.", key, fy))

for r in (rows1, rows2, rows3):
    random.shuffle(r)          # so the three sheets are not aligned row by row

wb = Workbook()
bold = Font(bold=True)
answer_key = []

# Sheet 1: BRSR style, header in row 1
ws = wb.active
ws.title = "BRSR_Style"
ws.append(["Sl. No.", "Principle / Topic", "Disclosure Question", "Response"])
for c in ws[1]:
    c.font = bold
for i, (topic, q, key, fy) in enumerate(rows1, start=1):
    ws.append([i, topic, q, ""])
    answer_key.append((f"S1-{i:03d}", "BRSR_Style", ws.max_row, key, fy))

# Sheet 2: GRI style, merged title, header in row 3
ws = wb.create_sheet("GRI_Style")
ws.merge_cells("A1:E1")
ws["A1"] = "Sustainability Data Request - GRI Aligned"
ws["A1"].font = Font(bold=True, size=13)
ws.append([])
ws.append(["Ref", "Topic", "Information requested", "Answer", "Evidence"])
for c in ws[3]:
    c.font = bold
for i, (topic, q, key, fy) in enumerate(rows2, start=1):
    ws.append([f"G-{i:03d}", topic, q, "", ""])
    answer_key.append((f"S2-{i:03d}", "GRI_Style", ws.max_row, key, fy))

# Sheet 3: Supplier survey, header in row 2
ws = wb.create_sheet("Supplier_Survey")
ws.append(["Customer ESG assessment - please complete all rows"])
ws.append(["ID", "Section", "Query", "Reply"])
for c in ws[2]:
    c.font = bold
for i, (topic, q, key, fy) in enumerate(rows3, start=1):
    ws.append([f"Q{i}", topic, q, ""])
    answer_key.append((f"S3-{i:03d}", "Supplier_Survey", ws.max_row, key, fy))

wb.save("data/questionnaire/esg_questionnaire.xlsx")

with open("data/questionnaire/questions_key.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["question_id", "sheet", "excel_row", "metric_key", "fy"])
    w.writerows(answer_key)

print("Questions:", len(answer_key))
print("Sheets:", wb.sheetnames)
print("Created: data/questionnaire/esg_questionnaire.xlsx and questions_key.csv")