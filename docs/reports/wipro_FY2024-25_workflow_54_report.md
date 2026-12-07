# ESG report: wipro, FY2024-25

_Calculations use Python and versioned emission factors._

Workflow ID: 54

## Workflow plan

- **research**: identify required disclosures that still lack evidence
- **esg_mapping**: a questionnaire was supplied, so each question is mapped to evidence with sources
- **calculation**: deterministic emission totals and recomputation with versioned factors
- **verification**: detect conflicting values (value, unit, actual vs estimated) and escalate
- **compliance**: separate missing disclosures from non-compliance
- **report_generation**: produce the report with source references for every figure

## Calculations

- **scope1_plus_scope2**: 31,462 tCO2e. Formula: Scope1 + Scope2 (reported values).
  - Note: estimated value 24100.0 (wipro_esg_workbook.xlsx Draft_Estimates!B4) excluded from the calculation and flagged for review; actual value 23416.0 used
- **scope2_market_recomputed**: 22,932.8969 tCO2e. Formula: D_MWh x grid factor.
  - Emission factor: grid_in_avg, version CEA-CO2-Baseline-v21.0.
  - Reported Scope 2: 23,416 (variance -2.1%).
  - Assumption: Assumes (A) is renewable electricity with zero market-based emissions and (D) is grid electricity. Compare with the reported Scope 2 and review.
- **scope2_location_recomputed**: 138,927.3308 tCO2e. Formula: (A_MWh + D_MWh) x grid factor.
  - Emission factor: grid_in_avg, version CEA-CO2-Baseline-v21.0.
  - Reported Scope 2: 23,416 (variance 493.3%).
  - Assumption: Assumes (A) is renewable electricity with zero market-based emissions and (D) is grid electricity. Compare with the reported Scope 2 and review.

## Conflicts escalated for review

- verification: actual vs estimated value mismatch
  - 23,416 tCO2e (actual) at wipro_brsr.pdf, p31
  - 24,100 tCO2e (estimated) at wipro_esg_workbook.xlsx, Draft_Estimates!B4
- verification: actual vs estimated value mismatch
  - 23,416 tCO2e (actual) at wipro_esg_workbook.xlsx, Emissions!B5
  - 24,100 tCO2e (estimated) at wipro_esg_workbook.xlsx, Draft_Estimates!B4
- verification: value mismatch across documents
  - 949 kilolitres (actual) at wipro_brsr.pdf, p29
  - 1,292,138 kL (actual) at wipro_esg_workbook.xlsx, Water!B5
- verification: value mismatch across documents
  - 879,030 kilolitres (actual) at wipro_brsr.pdf, p33
  - 1,292,138 kL (actual) at wipro_esg_workbook.xlsx, Water!B5
- verification: value mismatch across documents
  - 949 kilolitres (actual) at wipro_brsr.pdf, p34
  - 1,292,138 kL (actual) at wipro_esg_workbook.xlsx, Water!B5

## Compliance status

| Requirement | Status |
|---|---|
| Total energy consumption | disclosed |
| Scope 1 GHG emissions | disclosed |
| Scope 2 GHG emissions | disclosed |
| Water withdrawal | disclosed |
| Waste generated | disclosed |
| Scope 3 GHG emissions | not_required_not_material |

## Questionnaire answers (325 questions)

Status counts: answered 137, conflict 14, not_found 174

| Question | Answer | Source | Confidence |
|---|---|---|---|
| Provide the number of days of accounts payable for FY 2024-25. | 120.16 | wipro_brsr.pdf p15 | 0.99 |
| Provide the total water discharged (kL) for FY 2024-25. | 949 kilolitres | wipro_brsr.pdf p34 | 0.99 |
| Provide the number of differently abled employees for FY 2023-24. | not_found | - | 0.0 |
| Provide the particulate matter emissions (tonnes) for FY 2024-25. | 3.17 Tonne | wipro_brsr.pdf p30 | 0.99 |
| Provide the total energy consumed (MJ) for FY 2024-25. | 756,175,527.8 Megajoule | wipro_brsr.pdf p28 | 0.99 |
| Provide the inputs sourced directly from MSMEs (%) for FY 2023-24. | 4.79 | wipro_brsr.pdf p39 | 0.99 |
| Provide the well-being spend as a percentage of revenue for FY 2023-24. | 1.04 | wipro_brsr.pdf p18 | 0.99 |
| Provide the employees trained on the Code of Business Conduct (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the other hazardous waste generated (metric tonnes) for FY 2024-25. | 28 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
| Provide the total Scope 3 emissions (tCO2e) for FY 2024-25. | 188,224 tCO2e | wipro_esg_workbook.xlsx Emissions!B7 | 0.99 |
| Provide the number of women on the Board of Directors for FY 2023-24. | not_found | - | 0.0 |
| Provide the sexual harassment complaints filed for FY 2024-25. | 125 | wipro_brsr.pdf p26 | 0.9 |
| Provide the shareholder complaints received for FY 2023-24. | not_found | - | 0.0 |
| Provide the total water withdrawal (kL) for FY 2024-25. | 1,308,480 kilolitres | wipro_brsr.pdf p29 | 0.95 |
| Provide the plastic waste generated (metric tonnes) for FY 2024-25. | 97 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
| Provide the total water consumption (kL) for FY 2024-25. | 1,307,531 kL | wipro_esg_workbook.xlsx Water!B7 | 0.99 |
| Provide the capex on green infrastructure (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the permanent employees paid equal to minimum wage (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the waste recycled (metric tonnes) for FY 2023-24. | 3,131 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
| Provide the total energy consumed (MJ) for FY 2023-24. | 732,124,678 Megajoule | wipro_brsr.pdf p28 | 0.99 |
| Provide the total water withdrawal (kL) for FY 2023-24. | 1,033,818 kilolitres | wipro_brsr.pdf p29 | 0.7 |
| Provide the waste sent to landfill (metric tonnes) for FY 2024-25. | 8,646 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
| Provide the permanent employees paid equal to minimum wage (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the total Scope 1 emissions (tCO2e) for FY 2024-25. | 8,046 tCO2e | wipro_esg_workbook.xlsx Emissions!B4 | 1.0 |
| Provide the inputs sourced directly from within India (%) for FY 2023-24. | 28.13 | wipro_brsr.pdf p39 | 0.99 |
| Provide the complaints on working conditions filed for FY 2023-24. | 0 | wipro_brsr.pdf p21 | 0.95 |
| Provide the Scope 1 and 2 emission intensity (kgCO2 per sq m) for FY 2024-25. | 13.26 | wipro_brsr.pdf p31 | 0.99 |
| Provide the number of permanent female employees for FY 2024-25. | 83,666 persons | wipro_esg_workbook.xlsx Workforce!B5 | 0.99 |
| Provide the electricity consumed from renewable sources (MJ) for FY 2024-25. | 588,140,791.6 MJ | wipro_esg_workbook.xlsx Energy!B4 | 1.0 |
| Provide the number of differently abled employees for FY 2024-25. | not_found | - | 0.0 |
| Provide the wage cost share in metropolitan areas (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the complaints on health and safety filed for FY 2023-24. | not_found | - | 0.0 |
| Provide the SOx emissions (tonnes) for FY 2023-24. | 6.04 Tonne | wipro_brsr.pdf p30 | 1.0 |
| Provide the waste sent to landfill (metric tonnes) for FY 2023-24. | 2,302 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
| Provide the total water discharged (kL) for FY 2023-24. | 556 kilolitres | wipro_brsr.pdf p34 | 1.0 |
| Provide the employee turnover rate (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the gross wages paid to females as a % of total wages for FY 2024-25. | 25.92 | wipro_brsr.pdf p26 | 0.99 |
| Provide the number of permanent employees for FY 2023-24. | 3 | wipro_brsr.pdf p19 | 0.98 |
| Provide the shareholder complaints received for FY 2024-25. | not_found | - | 0.0 |
| Provide the well-being spend as a percentage of revenue for FY 2024-25. | 1 | wipro_brsr.pdf p18 | 0.99 |
| Provide the capex on green infrastructure (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the number of women on the Board of Directors for FY 2024-25. | not_found | - | 0.0 |
| Provide the construction and demolition waste (metric tonnes) for FY 2024-25. | 8,888 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
| Provide the permanent employees trained on skill upgradation (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the groundwater withdrawal (kL) for FY 2023-24. | 37,749 kL | wipro_esg_workbook.xlsx Water!D4 | 1.0 |
| Provide the SOx emissions (tonnes) for FY 2024-25. | 2.81 Tonne | wipro_brsr.pdf p30 | 0.99 |
| Provide the purchases from related parties as a % of total purchases for FY 2023-24. | 30.89 | wipro_brsr.pdf p15 | 0.99 |
| Provide the water intensity (litres per person per day) for FY 2024-25. | conflict | wipro_brsr.pdf p29 | 0.8 |
| Provide the other hazardous waste generated (metric tonnes) for FY 2023-24. | conflict | wipro_esg_workbook.xlsx Waste!D9 | 1.0 |
| Provide the third party water withdrawal (kL) for FY 2023-24. | 996,070 kL | wipro_esg_workbook.xlsx Water!D5 | 0.99 |
| Provide the permanent employees trained on skill upgradation (%) for FY 2023-24. | 19.21 % | wipro_brsr.pdf p4 | 0.8 |
| Provide the permanent employees trained on health and safety (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the electricity consumed from renewable sources (MJ) for FY 2023-24. | 520,487,233 MJ | wipro_esg_workbook.xlsx Energy!D4 | 1.0 |
| Provide the employee turnover rate (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the purchases from related parties as a % of total purchases for FY 2024-25. | 0.3 | wipro_brsr.pdf p15 | 0.99 |
| Provide the construction and demolition waste (metric tonnes) for FY 2023-24. | 2,240 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
| Provide the water intensity (litres per person per day) for FY 2023-24. | conflict | wipro_brsr.pdf p29 | 0.95 |
| Provide the complaints on health and safety filed for FY 2024-25. | not_found | - | 0.0 |
| Provide the complaints received from customers for FY 2024-25. | not_found | - | 0.0 |
| Provide the inputs sourced directly from within India (%) for FY 2024-25. | 25.84 | wipro_brsr.pdf p39 | 0.99 |
| Provide the e-waste generated (metric tonnes) for FY 2024-25. | 171 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
| Provide the total waste generated (metric tonnes) for FY 2024-25. | 8,726 metrictonnes | wipro_brsr.pdf p32 | 0.9 |
| Provide the lost time injury frequency rate for FY 2023-24. | 0.18 | wipro_social_governance.docx table1 row1 col2 | 0.99 |
| Provide the total Scope 2 emissions (tCO2e) for FY 2023-24. | 32,412.51 tCO2e | wipro_esg_workbook.xlsx Emissions!D5 | 1.0 |
| Provide the particulate matter emissions (tonnes) for FY 2023-24. | 1.48 Tonne | wipro_brsr.pdf p30 | 0.99 |
| Provide the plastic waste generated (metric tonnes) for FY 2023-24. | 77 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
| Provide the R&D spend on environmental and social technologies (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the NOx emissions (tonnes) for FY 2024-25. | 25.74 Tonne | wipro_brsr.pdf p30 | 0.99 |
| Provide the employees trained on the Code of Business Conduct (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the total waste generated (metric tonnes) for FY 2023-24. | 3,134 metrictonnes | wipro_brsr.pdf p32 | 0.95 |
| Provide the Scope 1 and 2 emission intensity (kgCO2 per sq m) for FY 2023-24. | 16.07 | wipro_brsr.pdf p31 | 1.0 |
| Provide the total recordable work-related injuries for FY 2023-24. | 66 | wipro_social_governance.docx table1 row2 col2 | 0.99 |
| Provide the electricity consumed from non-renewable sources (MJ) for FY 2023-24. | conflict | wipro_esg_workbook.xlsx Energy!D6 | 0.99 |
| Provide the employees trained on human rights (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the wage cost share in metropolitan areas (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the R&D spend on environmental and social technologies (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the sexual harassment complaints filed for FY 2023-24. | 93 | wipro_brsr.pdf p26 | 0.95 |
| Provide the number of work-related fatalities for FY 2023-24. | 0 | wipro_social_governance.docx table1 row3 col2 | 0.99 |
| Provide the gross wages paid to females as a % of total wages for FY 2023-24. | 27.5 | wipro_brsr.pdf p26 | 0.99 |
| Provide the inputs sourced directly from MSMEs (%) for FY 2024-25. | 3.99 | wipro_brsr.pdf p39 | 0.99 |
| Provide the discrimination at workplace complaints filed for FY 2023-24. | not_found | - | 0.0 |
| Provide the discrimination at workplace complaints filed for FY 2024-25. | 8 | wipro_social_governance.docx table2 row2 col1 | 0.95 |
| Provide the groundwater withdrawal (kL) for FY 2024-25. | 16,342 kL | wipro_esg_workbook.xlsx Water!B4 | 0.99 |
| Provide the total Scope 3 emissions (tCO2e) for FY 2023-24. | 172,188 tCO2e | wipro_esg_workbook.xlsx Emissions!D7 | 1.0 |
| Provide the number of work-related fatalities for FY 2024-25. | 1 | wipro_social_governance.docx table1 row3 col1 | 0.99 |
| Provide the complaints received from customers for FY 2023-24. | not_found | - | 0.0 |
| Provide the total employees including other than permanent for FY 2024-25. | 189,764 | wipro_brsr.pdf p25 | 0.98 |
| Provide the total recordable work-related injuries for FY 2024-25. | 102 | wipro_social_governance.docx table1 row2 col1 | 0.99 |
| Provide the number of days of accounts payable for FY 2023-24. | 126.72 | wipro_brsr.pdf p15 | 0.99 |
| Provide the third party water withdrawal (kL) for FY 2024-25. | 1,292,138 kL | wipro_esg_workbook.xlsx Water!B5 | 0.99 |
| Provide the energy intensity per square metre (kWh per sq mt) for FY 2024-25. | 88.36 | wipro_brsr.pdf p28 | 0.99 |
| Provide the number of permanent female employees for FY 2023-24. | not_found | - | 0.0 |
| Provide the total employees including other than permanent for FY 2023-24. | 80.43 | wipro_brsr.pdf p25 | 0.99 |
| Provide the total Scope 1 emissions (tCO2e) for FY 2023-24. | 6,515.4 tCO2e | wipro_esg_workbook.xlsx Emissions!D4 | 0.99 |
| Provide the electricity consumed from non-renewable sources (MJ) for FY 2024-25. | conflict | wipro_esg_workbook.xlsx Energy!B6 | 0.99 |
| Provide the total water consumption (kL) for FY 2023-24. | 1,033,262 kL | wipro_esg_workbook.xlsx Water!D7 | 0.99 |
| Provide the permanent employees trained on health and safety (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the total fuel consumption from non-renewable sources (MJ) for FY 2023-24. | conflict | wipro_esg_workbook.xlsx Energy!D7 | 0.99 |
| Provide the complaints on working conditions filed for FY 2024-25. | 743 | wipro_brsr.pdf p21 | 0.9 |
| Provide the waste recycled (metric tonnes) for FY 2024-25. | 4,833 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
| Provide the total Scope 2 emissions (tCO2e) for FY 2024-25. | conflict | wipro_esg_workbook.xlsx Emissions!B5 | 0.99 |
| Provide the lost time injury frequency rate for FY 2024-25. | 0.27 | wipro_social_governance.docx table1 row1 col1 | 1.0 |
| Provide the energy intensity per square metre (kWh per sq mt) for FY 2023-24. | 83.95 | wipro_brsr.pdf p28 | 0.99 |
| Provide the total fuel consumption from non-renewable sources (MJ) for FY 2024-25. | conflict | wipro_esg_workbook.xlsx Energy!B7 | 0.99 |
| Provide the employees trained on human rights (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the number of permanent employees for FY 2024-25. | 6,761 | wipro_brsr.pdf p19 | 0.78 |
| Provide the NOx emissions (tonnes) for FY 2023-24. | 26.93 Tonne | wipro_brsr.pdf p30 | 0.99 |
| Provide the e-waste generated (metric tonnes) for FY 2023-24. | 363 metrictonnes | wipro_brsr.pdf p32 | 1.0 |
| Information requested | not_found | - | 0.0 |
| Report the job creation in metros for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the water drawn from groundwater for the reporting period ending 31 March 2025. | 16,342 kL | wipro_esg_workbook.xlsx Water!B4 | 0.99 |
| Report the total effluent volume discharged for the reporting period ending 31 March 2024. | 949 kilolitres | wipro_brsr.pdf p34 | 0.9 |
| Report the value chain greenhouse gas emissions for the reporting period ending 31 March 2024. | 188,224 tCO2e | wipro_brsr.pdf p34 | 0.99 |
| Report the skills training coverage for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the female board members for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the count of recordable injuries for the reporting period ending 31 March 2024. | 102 | wipro_social_governance.docx table1 row2 col1 | 0.99 |
| Report the ethics code training coverage for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the total volume of water withdrawn for the reporting period ending 31 March 2025. | 1,308,480 kilolitres | wipro_brsr.pdf p29 | 0.8 |
| Report the annual attrition rate for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the waste diverted through recycling for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the health and safety grievances for the reporting period ending 31 March 2025. | 486 | wipro_brsr.pdf p21 | 0.7 |
| Report the share of domestic procurement for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the indirect emissions from purchased electricity for the reporting period ending 31 March 2024. | 23,416 tCO2e | wipro_brsr.pdf p31 | 0.99 |
| Report the women in the permanent workforce for the reporting period ending 31 March 2025. | 83,666 persons | wipro_esg_workbook.xlsx Workforce!B5 | 0.99 |
| Report the green capital expenditure share for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the customer grievances received for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the employee wellbeing expenditure ratio for the reporting period ending 31 March 2024. | 1 | wipro_brsr.pdf p18 | 0.99 |
| Report the health and safety grievances for the reporting period ending 31 March 2024. | 486 | wipro_brsr.pdf p21 | 0.7 |
| Report the grid and fossil electricity use for the reporting period ending 31 March 2025. | 116,279,477 Megajoule | wipro_brsr.pdf p28 | 0.9 |
| Report the discrimination grievances received for the reporting period ending 31 March 2024. | 8 | wipro_social_governance.docx table2 row2 col1 | 0.85 |
| Report the employees with disabilities for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the total workforce headcount for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the female share of wages paid for the reporting period ending 31 March 2025. | 25.92 | wipro_brsr.pdf p26 | 0.99 |
| Report the employee wellbeing expenditure ratio for the reporting period ending 31 March 2025. | 1 | wipro_brsr.pdf p18 | 0.99 |
| Report the LTIFR per million person-hours for the reporting period ending 31 March 2025. | 0.27 | wipro_brsr.pdf p21 | 1.0 |
| Report the waste diverted through recycling for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the grid and fossil electricity use for the reporting period ending 31 March 2024. | 116,279,477 Megajoule | wipro_brsr.pdf p28 | 0.8 |
| Report the payables days for the reporting period ending 31 March 2024. | 120.16 | wipro_brsr.pdf p15 | 0.99 |
| Report the electronic waste volume for the reporting period ending 31 March 2025. | 171 tonnes | wipro_esg_workbook.xlsx Waste!B5 | 0.98 |
| Report the share of procurement from small producers for the reporting period ending 31 March 2025. | 3.99 | wipro_brsr.pdf p39 | 0.99 |
| Report the indirect emissions from purchased electricity for the reporting period ending 31 March 2025. | 23,416 tCO2e | wipro_brsr.pdf p31 | 0.99 |
| Report the hazardous waste volume for the reporting period ending 31 March 2025. | conflict | wipro_esg_workbook.xlsx Waste!B9 | 1.0 |
| Report the share of domestic procurement for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the water purchased from third parties for the reporting period ending 31 March 2025. | 1,292,138 kL | wipro_esg_workbook.xlsx Water!B5 | 0.99 |
| Report the fossil fuel consumption for the reporting period ending 31 March 2025. | 41,493,714.7 Megajoule | wipro_brsr.pdf p28 | 0.9 |
| Report the annual attrition rate for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the plastic waste volume for the reporting period ending 31 March 2025. | 97 metrictonnes | wipro_brsr.pdf p32 | 1.0 |
| Report the workplace deaths for the reporting period ending 31 March 2025. | 1 | wipro_brsr.pdf p21 | 0.98 |
| Report the total volume of water withdrawn for the reporting period ending 31 March 2024. | 1,308,480 kilolitres | wipro_brsr.pdf p29 | 0.7 |
| Report the working-condition grievances for the reporting period ending 31 March 2025. | 743 | wipro_brsr.pdf p21 | 0.8 |
| Report the safety training coverage for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the renewable electricity use for the reporting period ending 31 March 2024. | 588,140,791.6 MJ | wipro_esg_workbook.xlsx Energy!B4 | 1.0 |
| Report the hazardous waste volume for the reporting period ending 31 March 2024. | conflict | wipro_esg_workbook.xlsx Waste!B9 | 0.99 |
| Report the electronic waste volume for the reporting period ending 31 March 2024. | 171 tonnes | wipro_esg_workbook.xlsx Waste!B5 | 0.99 |
| Report the discrimination grievances received for the reporting period ending 31 March 2025. | 8 | wipro_social_governance.docx table2 row2 col1 | 0.9 |
| Report the total effluent volume discharged for the reporting period ending 31 March 2025. | 949 kilolitres | wipro_brsr.pdf p34 | 0.95 |
| Report the share of procurement from small producers for the reporting period ending 31 March 2024. | 3.99 | wipro_brsr.pdf p39 | 0.99 |
| Report the energy use per unit of floor area for the reporting period ending 31 March 2025. | 88.36 | wipro_brsr.pdf p28 | 0.99 |
| Report the sulphur oxide air emissions for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the investor grievances received for the reporting period ending 31 March 2024. | 0 | wipro_brsr.pdf p5 | 0.7 |
| Report the plastic waste volume for the reporting period ending 31 March 2024. | 97 metrictonnes | wipro_brsr.pdf p32 | 1.0 |
| Report the particulate air emissions for the reporting period ending 31 March 2024. | 3.17 Tonne | wipro_brsr.pdf p30 | 0.99 |
| Report the water use per person per day for the reporting period ending 31 March 2025. | conflict | wipro_brsr.pdf p29 | 0.6 |
| Report the total volume of water consumed for the reporting period ending 31 March 2025. | conflict | wipro_brsr.pdf p29 | 0.7 |
| Report the energy use per unit of floor area for the reporting period ending 31 March 2024. | 88.36 | wipro_brsr.pdf p28 | 0.99 |
| Report the overall energy consumption for the reporting period ending 31 March 2025. | 588,140,791.6 Megajoule | wipro_brsr.pdf p28 | 0.8 |
| Report the nitrogen oxide air emissions for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the investor grievances received for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the direct greenhouse gas emissions for the reporting period ending 31 March 2024. | 8,046 tCO2e | wipro_brsr.pdf p31 | 0.99 |
| Report the total weight of waste generated for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the green capital expenditure share for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the R&D share for sustainability for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the overall energy consumption for the reporting period ending 31 March 2024. | 588,140,791.6 Megajoule | wipro_brsr.pdf p28 | 0.8 |
| Report the safety training coverage for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the working-condition grievances for the reporting period ending 31 March 2024. | 743 | wipro_brsr.pdf p21 | 0.9 |
| Report the LTIFR per million person-hours for the reporting period ending 31 March 2024. | 0.27 | wipro_brsr.pdf p21 | 0.99 |
| Report the particulate air emissions for the reporting period ending 31 March 2025. | 3.17 Tonne | wipro_brsr.pdf p30 | 0.99 |
| Report the human rights training coverage for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the nitrogen oxide air emissions for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the water drawn from groundwater for the reporting period ending 31 March 2024. | 16,342 kL | wipro_esg_workbook.xlsx Water!B4 | 0.99 |
| Report the waste disposed by landfilling for the reporting period ending 31 March 2025. | 8,646 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
| Report the customer grievances received for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the women in the permanent workforce for the reporting period ending 31 March 2024. | 83,666 persons | wipro_esg_workbook.xlsx Workforce!B5 | 1.0 |
| Report the related-party purchase share for the reporting period ending 31 March 2025. | 0.3 | wipro_brsr.pdf p15 | 0.99 |
| Report the harassment grievances received for the reporting period ending 31 March 2024. | 125 | wipro_brsr.pdf p26 | 0.9 |
| Report the total workforce headcount for the reporting period ending 31 March 2024. | 189,764 | wipro_brsr.pdf p25 | 0.98 |
| Report the emissions intensity per floor area for the reporting period ending 31 March 2024. | 13.26 | wipro_brsr.pdf p31 | 0.97 |
| Report the water use per person per day for the reporting period ending 31 March 2024. | conflict | wipro_brsr.pdf p33 | 0.6 |
| Report the count of recordable injuries for the reporting period ending 31 March 2025. | 102 | wipro_social_governance.docx table1 row2 col1 | 1.0 |
| Report the permanent headcount for the reporting period ending 31 March 2024. | 187,872 | wipro_brsr.pdf p25 | 0.8 |
| Report the R&D share for sustainability for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the related-party purchase share for the reporting period ending 31 March 2024. | 0.3 | wipro_brsr.pdf p15 | 0.99 |
| Report the direct greenhouse gas emissions for the reporting period ending 31 March 2025. | 8,046 tCO2e | wipro_brsr.pdf p31 | 1.0 |
| Report the payables days for the reporting period ending 31 March 2025. | 120.16 | wipro_brsr.pdf p15 | 0.99 |
| Report the staff paid at minimum wage for the reporting period ending 31 March 2025. | 0 | wipro_brsr.pdf p26 | 0.6 |
| Report the permanent headcount for the reporting period ending 31 March 2025. | 187,872 | wipro_brsr.pdf p25 | 0.7 |
| Report the water purchased from third parties for the reporting period ending 31 March 2024. | 1,292,138 kL | wipro_esg_workbook.xlsx Water!B5 | 0.98 |
| Report the emissions intensity per floor area for the reporting period ending 31 March 2025. | 13.26 | wipro_brsr.pdf p31 | 0.99 |
| Report the job creation in metros for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the total volume of water consumed for the reporting period ending 31 March 2024. | conflict | wipro_brsr.pdf p29 | 0.8 |
| Report the fossil fuel consumption for the reporting period ending 31 March 2024. | 41,493,714.7 Megajoule | wipro_brsr.pdf p28 | 0.8 |
| Report the skills training coverage for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the value chain greenhouse gas emissions for the reporting period ending 31 March 2025. | 188,224 tCO2e | wipro_brsr.pdf p34 | 0.99 |
| Report the harassment grievances received for the reporting period ending 31 March 2025. | 195 | wipro_social_governance.docx table2 row1 col1 | 0.7 |
| Report the sulphur oxide air emissions for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the construction and demolition debris for the reporting period ending 31 March 2024. | 8,888 tonnes | wipro_esg_workbook.xlsx Waste!B7 | 1.0 |
| Report the female board members for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the renewable electricity use for the reporting period ending 31 March 2025. | 588,140,791.6 MJ | wipro_esg_workbook.xlsx Energy!B4 | 1.0 |
| Report the construction and demolition debris for the reporting period ending 31 March 2025. | 8,888 tonnes | wipro_esg_workbook.xlsx Waste!B7 | 0.98 |
| Report the female share of wages paid for the reporting period ending 31 March 2024. | 25.92 | wipro_brsr.pdf p26 | 0.99 |
| Report the waste disposed by landfilling for the reporting period ending 31 March 2024. | 8,646 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
| Report the ethics code training coverage for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the total weight of waste generated for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the employees with disabilities for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the staff paid at minimum wage for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the workplace deaths for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the human rights training coverage for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Please tell us what share of staff received health and safety training during the financial year before that. | not_found | - | 0.0 |
| Please tell us what share of staff received human rights training during the financial year before that. | not_found | - | 0.0 |
| Please tell us your emissions from the wider value chain during the financial year before that. | not_found | - | 0.0 |
| Please tell us how many permanent staff are women during the latest financial year. | not_found | - | 0.0 |
| Please tell us your energy use per square metre of floor space during the latest financial year. | not_found | - | 0.0 |
| Please tell us how many women sit on your board during the latest financial year. | not_found | - | 0.0 |
| Please tell us what share of staff received skills training during the latest financial year. | not_found | - | 0.0 |
| Please tell us your staff attrition rate during the latest financial year. | not_found | - | 0.0 |
| Please tell us what share of staff completed ethics training during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much water you bought from external suppliers during the financial year before that. | not_found | - | 0.0 |
| Please tell us how many fatalities occurred at work during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much water you consumed during the financial year before that. | not_found | - | 0.0 |
| Please tell us your water use per person per day during the latest financial year. | not_found | - | 0.0 |
| Please tell us your energy use per square metre of floor space during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much nitrogen oxide you emitted during the financial year before that. | not_found | - | 0.0 |
| Please tell us your total number of employees including contractors during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much electricity came from non-renewable sources during the latest financial year. | not_found | - | 0.0 |
| Please tell us what share of purchases came from within India during the latest financial year. | not_found | - | 0.0 |
| Please tell us what share of wages went to women during the financial year before that. | not_found | - | 0.0 |
| Please tell us how many discrimination complaints you received during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much waste you produced in total during the latest financial year. | not_found | - | 0.0 |
| Please tell us how many fatalities occurred at work during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much water you discharged during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much waste went to landfill during the financial year before that. | not_found | - | 0.0 |
| Please tell us your average days to pay suppliers during the latest financial year. | not_found | - | 0.0 |
| Please tell us what share of wages went to metropolitan staff during the financial year before that. | not_found | - | 0.0 |
| Please tell us what share of purchases came from small businesses during the latest financial year. | not_found | - | 0.0 |
| Please tell us how many discrimination complaints you received during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much electronic waste you produced during the financial year before that. | not_found | - | 0.0 |
| Please tell us your water use per person per day during the financial year before that. | not_found | - | 0.0 |
| Please tell us how many permanent staff are women during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much waste you produced in total during the financial year before that. | not_found | - | 0.0 |
| Please tell us what share of purchases came from small businesses during the financial year before that. | not_found | - | 0.0 |
| Please tell us how many recordable injuries occurred during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much fuel you burned during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much waste went to landfill during the latest financial year. | not_found | - | 0.0 |
| Please tell us how many customer complaints you received during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much electronic waste you produced during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much energy your organisation used in total during the latest financial year. | not_found | - | 0.0 |
| Please tell us what share of R&D went to sustainability technology during the latest financial year. | not_found | - | 0.0 |
| Please tell us how many employees have a disability during the latest financial year. | not_found | - | 0.0 |
| Please tell us what share of purchases came from within India during the financial year before that. | not_found | - | 0.0 |
| Please tell us how many sexual harassment complaints you received during the latest financial year. | not_found | - | 0.0 |
| Please tell us how many employees have a disability during the financial year before that. | not_found | - | 0.0 |
| Please tell us what share of capex went to green infrastructure during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much of your waste was recycled during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much fuel you burned during the latest financial year. | not_found | - | 0.0 |
| Please tell us your emissions from the wider value chain during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much electricity came from non-renewable sources during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much particulate matter you emitted during the financial year before that. | not_found | - | 0.0 |
| Please tell us your total number of employees including contractors during the latest financial year. | not_found | - | 0.0 |
| Please tell us how many sexual harassment complaints you received during the financial year before that. | not_found | - | 0.0 |
| Please tell us how many working-condition complaints were filed during the financial year before that. | not_found | - | 0.0 |
| Please tell us how many recordable injuries occurred during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much particulate matter you emitted during the latest financial year. | not_found | - | 0.0 |
| Please tell us what share of wages went to women during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much construction and demolition waste you produced during the latest financial year. | not_found | - | 0.0 |
| Please tell us your emissions from purchased electricity during the latest financial year. | not_found | - | 0.0 |
| Please tell us your Scope 1 and 2 emissions per square metre during the latest financial year. | not_found | - | 0.0 |
| Please tell us how many working-condition complaints were filed during the latest financial year. | not_found | - | 0.0 |
| Please tell us your Scope 1 and 2 emissions per square metre during the financial year before that. | not_found | - | 0.0 |
| Please tell us how many permanent staff you employ during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much energy your organisation used in total during the financial year before that. | not_found | - | 0.0 |
| Please tell us what share of staff earn exactly the minimum wage during the latest financial year. | not_found | - | 0.0 |
| Please tell us how many health and safety complaints were filed during the financial year before that. | not_found | - | 0.0 |
| Please tell us what share of staff received skills training during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much water you withdrew in total during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much groundwater you used during the financial year before that. | not_found | - | 0.0 |
| Please tell us how many permanent staff you employ during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much water you bought from external suppliers during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much water you withdrew in total during the latest financial year. | not_found | - | 0.0 |
| Please tell us how many health and safety complaints were filed during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much hazardous waste you produced during the latest financial year. | not_found | - | 0.0 |
| Please tell us what share of staff received health and safety training during the latest financial year. | not_found | - | 0.0 |
| Please tell us what share of staff earn exactly the minimum wage during the financial year before that. | not_found | - | 0.0 |
| Please tell us your lost time injury frequency rate during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much groundwater you used during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much construction and demolition waste you produced during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much sulphur oxide you emitted during the financial year before that. | not_found | - | 0.0 |
| Please tell us how many shareholder complaints you received during the financial year before that. | not_found | - | 0.0 |
| Please tell us your average days to pay suppliers during the financial year before that. | not_found | - | 0.0 |
| Please tell us how many customer complaints you received during the financial year before that. | not_found | - | 0.0 |
| Please tell us your direct emissions from fuel and owned sources during the financial year before that. | not_found | - | 0.0 |
| Please tell us what share of staff received human rights training during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much plastic waste you produced during the latest financial year. | not_found | - | 0.0 |
| Please tell us what share of staff completed ethics training during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much of your electricity came from renewables during the financial year before that. | not_found | - | 0.0 |
| Please tell us your lost time injury frequency rate during the financial year before that. | not_found | - | 0.0 |
| Please tell us what share of wages went to metropolitan staff during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much of your waste was recycled during the latest financial year. | not_found | - | 0.0 |
| Please tell us what share of revenue you spend on employee wellbeing during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much water you consumed during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much of your electricity came from renewables during the latest financial year. | not_found | - | 0.0 |
| Please tell us what share of revenue you spend on employee wellbeing during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much sulphur oxide you emitted during the latest financial year. | not_found | - | 0.0 |
| Please tell us how many shareholder complaints you received during the latest financial year. | not_found | - | 0.0 |
| Please tell us what share of R&D went to sustainability technology during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much water you discharged during the financial year before that. | not_found | - | 0.0 |
| Please tell us what share of purchases were from related parties during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much hazardous waste you produced during the financial year before that. | not_found | - | 0.0 |
| Please tell us what share of purchases were from related parties during the financial year before that. | not_found | - | 0.0 |
| Please tell us your emissions from purchased electricity during the financial year before that. | not_found | - | 0.0 |
| Please tell us how much nitrogen oxide you emitted during the latest financial year. | not_found | - | 0.0 |
| Please tell us your direct emissions from fuel and owned sources during the latest financial year. | not_found | - | 0.0 |
| Please tell us how much plastic waste you produced during the financial year before that. | not_found | - | 0.0 |
| Please tell us what share of capex went to green infrastructure during the latest financial year. | not_found | - | 0.0 |
| Please tell us your staff attrition rate during the financial year before that. | not_found | - | 0.0 |
| Please tell us how many women sit on your board during the financial year before that. | not_found | - | 0.0 |
