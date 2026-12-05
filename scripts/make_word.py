from docx import Document

doc = Document()
doc.add_heading("Wipro Limited - Social and Governance Summary, FY 2024-25", level=1)

doc.add_paragraph(
    "This summary is compiled from Wipro's Business Responsibility and "
    "Sustainability Report (BRSR) for the financial year April 1, 2024 to "
    "March 31, 2025. The reporting boundary is consolidated."
)
doc.add_paragraph(
    "Wipro reported total water consumption of 1,307.5 megalitres for FY 2024-25 "
    "across all locations under operational control. Of 9 board directors, "
    "2 are women (22.22%)."
)

doc.add_heading("Safety performance (BRSR Principle 3, Essential Indicator 11)", level=2)
rows = [
    ("Indicator", "FY 2024-25", "FY 2023-24", "Source"),
    ("Lost Time Injury Frequency Rate (per million person-hours)", "0.27", "0.18", "wipro_brsr.pdf p.21"),
    ("Total recordable work-related injuries", "102", "66", "wipro_brsr.pdf p.21"),
    ("Number of fatalities", "1", "0", "wipro_brsr.pdf p.21"),
    ("High consequence injuries (excluding fatalities)", "0", "0", "wipro_brsr.pdf p.21"),
]
t = doc.add_table(rows=len(rows), cols=4)
t.style = "Table Grid"
for i, r in enumerate(rows):
    for j, v in enumerate(r):
        t.cell(i, j).text = v

doc.add_heading("Human rights complaints (BRSR Principle 5, Essential Indicator 6)", level=2)
rows2 = [
    ("Complaint type", "Filed FY 2024-25", "Pending at year end", "Source"),
    ("Sexual harassment", "195", "36", "wipro_brsr.pdf p.26"),
    ("Discrimination at workplace", "8", "1", "wipro_brsr.pdf p.26"),
    ("Child labor", "0", "0", "wipro_brsr.pdf p.26"),
    ("Forced labor", "0", "0", "wipro_brsr.pdf p.26"),
]
t2 = doc.add_table(rows=len(rows2), cols=4)
t2.style = "Table Grid"
for i, r in enumerate(rows2):
    for j, v in enumerate(r):
        t2.cell(i, j).text = v

doc.add_heading("Governance and diversity", level=2)
doc.add_paragraph(
    "Code of Business Conduct training coverage was 92.21% of employees. "
    "Gross wages paid to females were 25.92% of total wages paid. "
    "Wipro has an anti-corruption and anti-bribery policy covered by its "
    "Code of Business Conduct, and reported no disciplinary action for "
    "bribery or corruption."
)

doc.save("data/word/wipro_social_governance.docx")
print("Created: data/word/wipro_social_governance.docx")