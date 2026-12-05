import csv
import os

os.makedirs("data/ground_truth", exist_ok=True)
DOC = "tata_steel_brsr.pdf"

# (metric_key, unit, page,
#  standalone FY25, standalone FY24, consolidated FY25, consolidated FY24, note)
G = [
    # Energy, Secondary basis (p.46)
    ("energy_total", "PJ", 46, 587.56, 569.33, 775.68, 733.55, "Secondary basis; report heading says Giga Joule but table says PJ"),
    ("energy_renew_elec", "PJ", 46, 0.38, 0.12, 0.65, 0.20, "Secondary basis"),
    ("energy_nonrenew_elec", "PJ", 46, 22.86, 19.42, 26.25, 24.96, "Secondary basis"),
    ("energy_fuel", "PJ", 46, 564.32, 549.79, 748.52, 708.20, "non-renewable fuel"),
    # Emissions (p.48, Scope 3 p.53)
    ("scope1", "Million tonnes CO2e", 48, 61, 59, 78, 77, "rounded to whole numbers in report"),
    ("scope2", "Million tonnes CO2e", 48, 5, 5, 6, 5, "location-based"),
    ("scope3", "Million tonnes CO2e", 53, 23, 23, 29, 25, "rounded to whole numbers in report"),
    ("nox", "Kilotonnes", 48, 24, 22, 32, 31, "stack NOx"),
    ("sox", "Kilotonnes", 48, 46, 45, 52, 52, "stack SOx"),
    ("pm", "Kilotonnes", 48, 8, 9, 10, 11, ""),
    # Water (p.47)
    ("water_withdrawal", "Million litres", 47, 110829, 110947, 389691, 371287, "Indian digit grouping in source"),
    ("water_consumption", "Million litres", 47, 98609, 96938, 126256, 121394, ""),
    ("water_ground", "Million litres", 47, 12377, 13303, 24196, 25963, ""),
    ("water_thirdparty", "Million litres", 47, 10304, 9864, 14764, 11991, ""),
    # Waste (p.49)
    ("waste_total", "tonnes", 49, 17352473, 17966926, 19071500, 20684603, "source prints 1,73,52,473 etc."),
    ("waste_plastic", "tonnes", 49, 2359, 2362, 3359, 2982, ""),
    ("waste_ewaste", "tonnes", 49, 201, 275, 435, 796, ""),
    ("waste_hazard", "tonnes", 49, 1227314, 1534826, 1352807, 1673610, "other hazardous waste"),
    ("waste_cd", "tonnes", 49, 1714, 3071, 65946, 66358, ""),
    ("waste_recycled", "tonnes", 49, 16479338, 12636283, 17413087, 13109082, "recycled row, not total recovered"),
    ("waste_landfill", "tonnes", 49, 15987, 359118, 61466, 428821, ""),
    # Safety, Employees category (p.35)
    ("ltifr", "per million person-hours", 35, 0.39, 0.51, 0.64, 0.69, "employees; workers reported separately"),
    ("injuries_recordable", "count", 35, 196, 219, 551, 382, "employees; workers reported separately"),
    ("fatalities", "count", 35, 1, 0, 1, 0, "employees; workers had 4 (FY25) standalone"),
    # Turnover, permanent employees total (p.8)
    ("turnover_rate", "%", 8, 7.1, 5.9, 8.9, 6.6, "permanent employees, total"),
]

rows = []
for key, unit, page, s25, s24, c25, c24, note in G:
    rows.append((key, "Tata Steel", "Standalone", "2024-25", s25, unit, page, DOC, note))
    rows.append((key, "Tata Steel", "Standalone", "2023-24", s24, unit, page, DOC, note))
    rows.append((key, "Tata Steel", "Consolidated", "2024-25", c25, unit, page, DOC, note))
    rows.append((key, "Tata Steel", "Consolidated", "2023-24", c24, unit, page, DOC, note))

with open("data/ground_truth/ground_truth_tata.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["metric_key", "company", "boundary", "fy", "value", "unit", "pdf_page", "document", "note"])
    w.writerows(rows)

print("Rows:", len(rows))
print("Metrics:", len(G))

