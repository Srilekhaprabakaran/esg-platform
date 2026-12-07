# ESG report: wipro, FY2024-25

_Calculations use Python and versioned emission factors._

Workflow ID: 55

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

Status counts: answered 2, not_found 323

| Question | Answer | Source | Confidence |
|---|---|---|---|
| Provide the number of days of accounts payable for FY 2024-25. | 120.16 | wipro_brsr.pdf p15 | 0.99 |
| Provide the total water discharged (kL) for FY 2024-25. | 949 kilolitres | wipro_brsr.pdf p34 | 0.99 |
| Provide the number of differently abled employees for FY 2023-24. | not_found | - | 0.0 |
| Provide the particulate matter emissions (tonnes) for FY 2024-25. | not_found | - | 0.0 |
| Provide the total energy consumed (MJ) for FY 2024-25. | not_found | - | 0.0 |
| Provide the inputs sourced directly from MSMEs (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the well-being spend as a percentage of revenue for FY 2023-24. | not_found | - | 0.0 |
| Provide the employees trained on the Code of Business Conduct (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the other hazardous waste generated (metric tonnes) for FY 2024-25. | not_found | - | 0.0 |
| Provide the total Scope 3 emissions (tCO2e) for FY 2024-25. | not_found | - | 0.0 |
| Provide the number of women on the Board of Directors for FY 2023-24. | not_found | - | 0.0 |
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
| Provide the permanent employees paid equal to minimum wage (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the total Scope 1 emissions (tCO2e) for FY 2024-25. | not_found | - | 0.0 |
| Provide the inputs sourced directly from within India (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the complaints on working conditions filed for FY 2023-24. | not_found | - | 0.0 |
| Provide the Scope 1 and 2 emission intensity (kgCO2 per sq m) for FY 2024-25. | not_found | - | 0.0 |
| Provide the number of permanent female employees for FY 2024-25. | not_found | - | 0.0 |
| Provide the electricity consumed from renewable sources (MJ) for FY 2024-25. | not_found | - | 0.0 |
| Provide the number of differently abled employees for FY 2024-25. | not_found | - | 0.0 |
| Provide the wage cost share in metropolitan areas (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the complaints on health and safety filed for FY 2023-24. | not_found | - | 0.0 |
| Provide the SOx emissions (tonnes) for FY 2023-24. | not_found | - | 0.0 |
| Provide the waste sent to landfill (metric tonnes) for FY 2023-24. | not_found | - | 0.0 |
| Provide the total water discharged (kL) for FY 2023-24. | not_found | - | 0.0 |
| Provide the employee turnover rate (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the gross wages paid to females as a % of total wages for FY 2024-25. | not_found | - | 0.0 |
| Provide the number of permanent employees for FY 2023-24. | not_found | - | 0.0 |
| Provide the shareholder complaints received for FY 2024-25. | not_found | - | 0.0 |
| Provide the well-being spend as a percentage of revenue for FY 2024-25. | not_found | - | 0.0 |
| Provide the capex on green infrastructure (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the number of women on the Board of Directors for FY 2024-25. | not_found | - | 0.0 |
| Provide the construction and demolition waste (metric tonnes) for FY 2024-25. | not_found | - | 0.0 |
| Provide the permanent employees trained on skill upgradation (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the groundwater withdrawal (kL) for FY 2023-24. | not_found | - | 0.0 |
| Provide the SOx emissions (tonnes) for FY 2024-25. | not_found | - | 0.0 |
| Provide the purchases from related parties as a % of total purchases for FY 2023-24. | not_found | - | 0.0 |
| Provide the water intensity (litres per person per day) for FY 2024-25. | not_found | - | 0.0 |
| Provide the other hazardous waste generated (metric tonnes) for FY 2023-24. | not_found | - | 0.0 |
| Provide the third party water withdrawal (kL) for FY 2023-24. | not_found | - | 0.0 |
| Provide the permanent employees trained on skill upgradation (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the permanent employees trained on health and safety (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the electricity consumed from renewable sources (MJ) for FY 2023-24. | not_found | - | 0.0 |
| Provide the employee turnover rate (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the purchases from related parties as a % of total purchases for FY 2024-25. | not_found | - | 0.0 |
| Provide the construction and demolition waste (metric tonnes) for FY 2023-24. | not_found | - | 0.0 |
| Provide the water intensity (litres per person per day) for FY 2023-24. | not_found | - | 0.0 |
| Provide the complaints on health and safety filed for FY 2024-25. | not_found | - | 0.0 |
| Provide the complaints received from customers for FY 2024-25. | not_found | - | 0.0 |
| Provide the inputs sourced directly from within India (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the e-waste generated (metric tonnes) for FY 2024-25. | not_found | - | 0.0 |
| Provide the total waste generated (metric tonnes) for FY 2024-25. | not_found | - | 0.0 |
| Provide the lost time injury frequency rate for FY 2023-24. | not_found | - | 0.0 |
| Provide the total Scope 2 emissions (tCO2e) for FY 2023-24. | not_found | - | 0.0 |
| Provide the particulate matter emissions (tonnes) for FY 2023-24. | not_found | - | 0.0 |
| Provide the plastic waste generated (metric tonnes) for FY 2023-24. | not_found | - | 0.0 |
| Provide the R&D spend on environmental and social technologies (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the NOx emissions (tonnes) for FY 2024-25. | not_found | - | 0.0 |
| Provide the employees trained on the Code of Business Conduct (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the total waste generated (metric tonnes) for FY 2023-24. | not_found | - | 0.0 |
| Provide the Scope 1 and 2 emission intensity (kgCO2 per sq m) for FY 2023-24. | not_found | - | 0.0 |
| Provide the total recordable work-related injuries for FY 2023-24. | not_found | - | 0.0 |
| Provide the electricity consumed from non-renewable sources (MJ) for FY 2023-24. | not_found | - | 0.0 |
| Provide the employees trained on human rights (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the wage cost share in metropolitan areas (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the R&D spend on environmental and social technologies (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the sexual harassment complaints filed for FY 2023-24. | not_found | - | 0.0 |
| Provide the number of work-related fatalities for FY 2023-24. | not_found | - | 0.0 |
| Provide the gross wages paid to females as a % of total wages for FY 2023-24. | not_found | - | 0.0 |
| Provide the inputs sourced directly from MSMEs (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the discrimination at workplace complaints filed for FY 2023-24. | not_found | - | 0.0 |
| Provide the discrimination at workplace complaints filed for FY 2024-25. | not_found | - | 0.0 |
| Provide the groundwater withdrawal (kL) for FY 2024-25. | not_found | - | 0.0 |
| Provide the total Scope 3 emissions (tCO2e) for FY 2023-24. | not_found | - | 0.0 |
| Provide the number of work-related fatalities for FY 2024-25. | not_found | - | 0.0 |
| Provide the complaints received from customers for FY 2023-24. | not_found | - | 0.0 |
| Provide the total employees including other than permanent for FY 2024-25. | not_found | - | 0.0 |
| Provide the total recordable work-related injuries for FY 2024-25. | not_found | - | 0.0 |
| Provide the number of days of accounts payable for FY 2023-24. | not_found | - | 0.0 |
| Provide the third party water withdrawal (kL) for FY 2024-25. | not_found | - | 0.0 |
| Provide the energy intensity per square metre (kWh per sq mt) for FY 2024-25. | not_found | - | 0.0 |
| Provide the number of permanent female employees for FY 2023-24. | not_found | - | 0.0 |
| Provide the total employees including other than permanent for FY 2023-24. | not_found | - | 0.0 |
| Provide the total Scope 1 emissions (tCO2e) for FY 2023-24. | not_found | - | 0.0 |
| Provide the electricity consumed from non-renewable sources (MJ) for FY 2024-25. | not_found | - | 0.0 |
| Provide the total water consumption (kL) for FY 2023-24. | not_found | - | 0.0 |
| Provide the permanent employees trained on health and safety (%) for FY 2024-25. | not_found | - | 0.0 |
| Provide the total fuel consumption from non-renewable sources (MJ) for FY 2023-24. | not_found | - | 0.0 |
| Provide the complaints on working conditions filed for FY 2024-25. | not_found | - | 0.0 |
| Provide the waste recycled (metric tonnes) for FY 2024-25. | not_found | - | 0.0 |
| Provide the total Scope 2 emissions (tCO2e) for FY 2024-25. | not_found | - | 0.0 |
| Provide the lost time injury frequency rate for FY 2024-25. | not_found | - | 0.0 |
| Provide the energy intensity per square metre (kWh per sq mt) for FY 2023-24. | not_found | - | 0.0 |
| Provide the total fuel consumption from non-renewable sources (MJ) for FY 2024-25. | not_found | - | 0.0 |
| Provide the employees trained on human rights (%) for FY 2023-24. | not_found | - | 0.0 |
| Provide the number of permanent employees for FY 2024-25. | not_found | - | 0.0 |
| Provide the NOx emissions (tonnes) for FY 2023-24. | not_found | - | 0.0 |
| Provide the e-waste generated (metric tonnes) for FY 2023-24. | not_found | - | 0.0 |
| Information requested | not_found | - | 0.0 |
| Report the job creation in metros for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the water drawn from groundwater for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the total effluent volume discharged for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the value chain greenhouse gas emissions for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the skills training coverage for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the female board members for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the count of recordable injuries for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the ethics code training coverage for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the total volume of water withdrawn for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the annual attrition rate for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the waste diverted through recycling for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the health and safety grievances for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the share of domestic procurement for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the indirect emissions from purchased electricity for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the women in the permanent workforce for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the green capital expenditure share for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the customer grievances received for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the employee wellbeing expenditure ratio for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the health and safety grievances for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the grid and fossil electricity use for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the discrimination grievances received for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the employees with disabilities for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the total workforce headcount for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the female share of wages paid for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the employee wellbeing expenditure ratio for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the LTIFR per million person-hours for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the waste diverted through recycling for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the grid and fossil electricity use for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the payables days for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the electronic waste volume for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the share of procurement from small producers for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the indirect emissions from purchased electricity for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the hazardous waste volume for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the share of domestic procurement for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the water purchased from third parties for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the fossil fuel consumption for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the annual attrition rate for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the plastic waste volume for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the workplace deaths for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the total volume of water withdrawn for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the working-condition grievances for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the safety training coverage for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the renewable electricity use for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the hazardous waste volume for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the electronic waste volume for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the discrimination grievances received for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the total effluent volume discharged for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the share of procurement from small producers for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the energy use per unit of floor area for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the sulphur oxide air emissions for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the investor grievances received for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the plastic waste volume for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the particulate air emissions for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the water use per person per day for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the total volume of water consumed for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the energy use per unit of floor area for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the overall energy consumption for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the nitrogen oxide air emissions for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the investor grievances received for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the direct greenhouse gas emissions for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the total weight of waste generated for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the green capital expenditure share for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the R&D share for sustainability for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the overall energy consumption for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the safety training coverage for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the working-condition grievances for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the LTIFR per million person-hours for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the particulate air emissions for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the human rights training coverage for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the nitrogen oxide air emissions for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the water drawn from groundwater for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the waste disposed by landfilling for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the customer grievances received for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the women in the permanent workforce for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the related-party purchase share for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the harassment grievances received for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the total workforce headcount for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the emissions intensity per floor area for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the water use per person per day for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the count of recordable injuries for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the permanent headcount for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the R&D share for sustainability for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the related-party purchase share for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the direct greenhouse gas emissions for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the payables days for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the staff paid at minimum wage for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the permanent headcount for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the water purchased from third parties for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the emissions intensity per floor area for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the job creation in metros for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the total volume of water consumed for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the fossil fuel consumption for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the skills training coverage for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the value chain greenhouse gas emissions for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the harassment grievances received for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the sulphur oxide air emissions for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the construction and demolition debris for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the female board members for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the renewable electricity use for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the construction and demolition debris for the reporting period ending 31 March 2025. | not_found | - | 0.0 |
| Report the female share of wages paid for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
| Report the waste disposed by landfilling for the reporting period ending 31 March 2024. | not_found | - | 0.0 |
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
