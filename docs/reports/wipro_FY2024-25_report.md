# ESG report: wipro, FY2024-25

_All figures carry a source reference. Calculations were made in Python with versioned emission factors, not by an LLM._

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

## Questionnaire answers (45 questions)

Status counts: answered 20, not_found 25

| Question | Answer | Source | Confidence |
|---|---|---|---|
| Provide the number of days of accounts payable for FY 2024-25. | 120.16 | wipro_brsr.pdf p15 | 1.0 |
| Provide the total water discharged (kL) for FY 2024-25. | 949 kilolitres | wipro_brsr.pdf p34 | 0.99 |
| Provide the number of differently abled employees for FY 2023-24. | not_found | - | 0.0 |
| Provide the particulate matter emissions (tonnes) for FY 2024-25. | 3.17 Tonne | wipro_brsr.pdf p30 | 0.99 |
| Provide the total energy consumed (MJ) for FY 2024-25. | 756,175,527.8 Megajoule | wipro_brsr.pdf p28 | 0.99 |
| Provide the number of days of accounts payable for FY 2024-25. | not_found | - | 0.0 |
| Provide the total water discharged (kL) for FY 2024-25. | not_found | - | 0.0 |
| Provide the particulate matter emissions (tonnes) for FY 2024-25. | not_found | - | 0.0 |
| Provide the total energy consumed (MJ) for FY 2024-25. | not_found | - | 0.0 |
| Provide the inputs sourced directly from MSMEs (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the well-being spend as a percentage of revenue for FY 2023-24. | not_found | - | 0.0 |
| Provide the employees trained on the Code of Business Conduct (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the other hazardous waste generated (metric tonnes) for FY 2024-25. | not_found | - | 0.0 |
| Provide the total Scope 3 emissions (tCO2e) for FY 2024-25. | not_found | - | 0.0 |
| Provide the sexual harassment complaints filed for FY 2024-25. | not_found | - | 0.0 |
| Provide the shareholder complaints received for FY 2023-24. | not_found | - | 0.0 |
| Provide the total water withdrawal (kL) for FY 2024-25. | not_found | - | 0.0 |
| Provide the plastic waste generated (metric tonnes) for FY 2024-25. | not_found | - | 0.0 |
| Provide the total water consumption (kL) for FY 2024-25. | not_found | - | 0.0 |
| Provide the capex on green infrastructure (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the permanent employees paid equal to minimum wage (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the waste recycled (metric tonnes) for FY 2023-24. | not_found | - | 0.0 |
| Provide the total energy consumed (MJ) for FY 2023-24. | not_found | - | 0.0 |
| Provide the total water withdrawal (kL) for FY 2023-24. | not_found | - | 0.0 |
| Provide the waste sent to landfill (metric tonnes) for FY 2024-25. | not_found | - | 0.0 |
| Provide the number of days of accounts payable for FY 2024-25. | 120.16 | wipro_brsr.pdf p15 | 0.99 |
| Provide the total water discharged (kL) for FY 2024-25. | 949 kilolitres | wipro_brsr.pdf p34 | 0.99 |
| Provide the particulate matter emissions (tonnes) for FY 2024-25. | 3.17 Tonne | wipro_brsr.pdf p30 | 0.99 |
| Provide the total energy consumed (MJ) for FY 2024-25. | 756,175,527.8 Megajoule | wipro_brsr.pdf p28 | 0.99 |
| Provide the inputs sourced directly from MSMEs (%) for FY 2023-24. | 4.79 | wipro_brsr.pdf p39 | 0.99 |
| Provide the well-being spend as a percentage of revenue for FY 2023-24. | 1.04 | wipro_brsr.pdf p18 | 0.99 |
| Provide the employees trained on the Code of Business Conduct (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the other hazardous waste generated (metric tonnes) for FY 2024-25. | 28 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
| Provide the total Scope 3 emissions (tCO2e) for FY 2024-25. | 188,224 tCO2e | wipro_esg_workbook.xlsx Emissions!B7 | 0.99 |
| Provide the sexual harassment complaints filed for FY 2024-25. | 195 | wipro_social_governance.docx table2 row1 col1 | 0.9 |
| Provide the shareholder complaints received for FY 2023-24. | not_found | - | 0.0 |
| Provide the total water withdrawal (kL) for FY 2024-25. | 1,308,480 kilolitres | wipro_brsr.pdf p29 | 0.8 |
| Provide the plastic waste generated (metric tonnes) for FY 2024-25. | 97 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
| Provide the total water consumption (kL) for FY 2024-25. | 1,307,531 kL | wipro_esg_workbook.xlsx Water!B7 | 0.99 |
| Provide the capex on green infrastructure (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the permanent employees paid equal to minimum wage (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the waste recycled (metric tonnes) for FY 2023-24. | 3,131 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
| Provide the total energy consumed (MJ) for FY 2023-24. | 732,124,678 Megajoule | wipro_brsr.pdf p28 | 0.99 |
| Provide the total water withdrawal (kL) for FY 2023-24. | 1,033,818 kilolitres | wipro_brsr.pdf p29 | 0.9 |
| Provide the waste sent to landfill (metric tonnes) for FY 2024-25. | 8,646 metrictonnes | wipro_brsr.pdf p32 | 0.99 |
