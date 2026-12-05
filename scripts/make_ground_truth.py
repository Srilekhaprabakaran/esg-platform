import csv
import os

os.makedirs("data/ground_truth", exist_ok=True)
DOC = "wipro_brsr.pdf"

# (metric_key, FY 2024-25, FY 2023-24, unit, PDF page, note)
G = [
    # Energy (p.28)
    ("energy_total", 756175527.8, 732124678, "MJ", 28, ""),
    ("energy_renew_elec", 588140791.6, 520487233, "MJ", 28, ""),
    ("energy_nonrenew_elec", 116279477, 162967923, "MJ", 28, ""),
    ("energy_fuel", 41493714.70, 37928403, "MJ", 28, "non-renewable fuel"),
    ("energy_intensity_area", 88.36, 83.95, "kWh/sq m", 28, ""),
    # Emissions
    ("scope1", 8046, 6515.4, "tCO2e", 31, ""),
    ("scope2", 23416, 32412.51, "tCO2e", 31, ""),
    ("scope3", 188224, 172188, "tCO2e", 34, "FY24 restated; boundary changed"),
    ("ghg_intensity_area", 13.26, 16.07, "kgCO2/sq m", 31, ""),
    ("nox", 25.74, 26.93, "tonnes", 30, ""),
    ("sox", 2.81, 6.04, "tonnes", 30, ""),
    ("pm", 3.17, 1.48, "tonnes", 30, ""),
    # Water (p.29)
    ("water_withdrawal", 1308480, 1033818, "kL", 29, ""),
    ("water_consumption", 1307531, 1033262, "kL", 29, ""),
    ("water_ground", 16342, 37749, "kL", 29, ""),
    ("water_thirdparty", 1292138, 996070, "kL", 29, ""),
    ("water_discharge", 949, 556, "kL", 29, ""),
    ("water_intensity_pp", 75.53, 120, "L/person/day", 29, ""),
    # Waste (p.32)
    ("waste_total", 13541, 5913, "tonnes", 32, ""),
    ("waste_plastic", 97, 77, "tonnes", 32, ""),
    ("waste_ewaste", 171, 363, "tonnes", 32, ""),
    ("waste_hazard", 28, 29, "tonnes", 32, "other hazardous waste"),
    ("waste_cd", 8888, 2240, "tonnes", 32, ""),
    ("waste_recycled", 4833, 3131, "tonnes", 32, "recycled row, not total recovered"),
    ("waste_landfill", 8646, 2302, "tonnes", 32, ""),
    # Workforce
    ("emp_perm_total", 225306, 225381, "persons", 4, "FY24 from p.19; p.25 says 225382 (source conflict)"),
    ("emp_perm_female", 83666, 82595, "persons", 4, "FY24 from p.19"),
    ("emp_total", 235415, 235931, "persons", 4, "FY24 from p.25"),
    ("emp_disabled", 2080, None, "persons", 4, "FY24 not reported; total incl. other than permanent"),
    ("board_women", 2, None, "persons", 4, "2 of 9 directors; FY24 not reported"),
    ("turnover_rate", 14.81, 13.95, "%", 4, "voluntary attrition, IT Services"),
    ("training_skill", 94.73, 82.49, "%", 19, ""),
    ("training_hs", 47.30, 14.53, "%", 19, ""),
    ("wellbeing_spend", 1.00, 1.04, "% of revenue", 18, ""),
    # Safety (p.21)
    ("ltifr", 0.27, 0.18, "per million person-hours", 21, ""),
    ("injuries_recordable", 102, 66, "count", 21, ""),
    ("fatalities", 1, 0, "count", 21, ""),
    ("complaints_wc", 1043, 743, "count", 21, ""),
    ("complaints_hs", 630, 486, "count", 21, ""),
    # Human rights
    ("posh_complaints", 195, 182, "count", 26, "sexual harassment, all employees"),
    ("discrim_complaints", 8, 9, "count", 26, ""),
    ("hr_training", 82.22, 80.43, "%", 25, "total employees"),
    ("wages_female", 25.92, 27.5, "%", 26, ""),
    ("min_wage_equal", 4.97, 3.64, "%", 25, "source prints 4,97 for FY25"),
    # Governance
    ("shareholder_complaints", 678, 771, "count", 5, ""),
    ("cobc_training", 92.21, None, "%", 11, "FY24 not reported"),
    ("days_payable", 120.16, 126.72, "days", 15, ""),
    ("rpt_purchases", 0.30, 30.89, "%", 15, "boundary changed to consolidated"),
    # Community and procurement
    ("msme_sourcing", 3.99, 4.79, "%", 39, ""),
    ("india_sourcing", 25.84, 28.13, "%", 39, ""),
    ("jobs_metro", 82.47, 81.26, "%", 40, ""),
    ("rd_investment", 33.15, 38.48, "%", 16, ""),
    ("capex_green", 15, 37.21, "%", 16, ""),
]

rows = []
for key, v25, v24, unit, page, note in G:
    rows.append((key, "Wipro", "2024-25", v25, unit, page, DOC, note))
    if v24 is not None:
        rows.append((key, "Wipro", "2023-24", v24, unit, page, DOC, note))

with open("data/ground_truth/ground_truth.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["metric_key", "company", "fy", "value", "unit", "pdf_page", "document", "note"])
    w.writerows(rows)

print("Rows:", len(rows))
print("Metrics:", len(G))
