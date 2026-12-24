# Hospital Revenue Cycle Pipeline

A small data pipeline, built in Python and SQL, that analyzes hospital encounter and billing data, checks it for quality problems, and produces the reports a hospital finance and quality team uses: revenue, denials, unbilled care, unpaid claims and 30-day readmissions.

> **About the data:** every patient, provider and facility in this dataset is **synthetic** (fictional). It was generated with `scripts/generate_data.py` to follow realistic healthcare patterns, such as payer mix, length of stay and denial rates, without containing any real patient information.

## Why this matters
Hospitals lose money when care is delivered but never billed, when claims are denied, and when payments sit unpaid for months. They also track quality measures such as 30-day readmissions. This project answers those questions from raw data and flags the data problems that would make the answers wrong.

## The data
| Table | Rows | What it holds |
|---|---:|---|
| `facilities` | 6 | Hospitals in Texas, with bed counts |
| `providers` | 60 | Doctors, their department and facility |
| `patients` | 3,000 | Demographics and insurance type (NULL = self-pay) |
| `encounters` | 7,024 | Every visit: Inpatient, Emergency or Outpatient, Jan 2025 to Nov 2026 |
| `diagnoses` | 9,071 | ICD-10 codes, 1 to 3 per encounter |
| `billing_claims` | 6,902 | Claims with payer, status, dates, billed and paid amounts, denial reasons |

How the tables join:

```
facilities ─┬─< providers
            └─< encounters >── patients
                    │
                    ├─< diagnoses        (one encounter, many diagnoses)
                    └─< billing_claims   (normally one claim per encounter)
```

Like real source data, this dataset includes quality problems: missing values, inconsistent labels, duplicate records and impossible timestamps. Finding and handling them is part of the project.

## Questions this project answers
1. **Data quality:** what is wrong with the raw data, and how much of it?
2. **Revenue:** how much has each facility and payer been paid, and what share of billed charges is collected?
3. **Denials:** which payers deny the most claims, why, and how many dollars are at risk?
4. **Unbilled care:** which discharged encounters were never billed, and what are they worth?
5. **Accounts receivable aging:** how much money is waiting in pending claims, by age bucket (0–30, 31–60, 61–90, 90+ days)?
6. **Length of stay:** what is the average stay by visit type?
7. **30-day readmissions:** how many inpatient stays begin within 30 days of a previous discharge?
8. **Provider workload:** which providers see the most encounters, and how much do they bill?

## How it works
```
data/hospital.db  →  pipeline.py runs each report in sql/  →  output/*.csv
                        
```
Data quality checks are in `sql/01_data_quality.sql` and are run separately.

## Project layout
```
data/                 raw CSV files (synthetic) and hospital.db
scripts/              generate_data.py (creates the synthetic data)
sql/schema.sql        table definitions
sql/0X_*.sql          one SQL file per business question
pipeline.py           runs the reports and writes results to output/
output/               report CSVs produced by the pipeline
```

## Running it
```
python3 pipeline.py
```
Requires Python 3 (it uses the built-in `sqlite3` module, so nothing else to install).

## Key findings

- **Data quality:** payer names had 13 spellings for only 4 payers, and 45 visits were billed twice, which overstated payments by $46,140. There were also 7 discharges dated before admission and 6 claims submitted before admission.
- **Revenue:** Medicare paid the most ($5.34M), but commercial insurers had the highest collection rate (51.4% of billed charges). Rates varied far more by payer (13.9% to 51.4%) than by hospital (32.1% to 36.6%).
- **Denials:** Medicaid had the highest denial rate (14.6%). The top reason was missing prior authorization: 190 claims worth $719,060 billed.
- **Unbilled care:** 164 discharged visits were never billed, worth $771,069 in charges.
- **Unpaid claims:** of 750 pending claims, 319 were more than 90 days old, holding $1.95M billed.
- **Length of stay:** inpatient stays averaged 4.11 days.
- **Readmissions:** 222 inpatient admissions came within 30 days of a previous discharge, from 174 patients.
- **Workload:** the busiest provider had 431 visits, far more than most.

## What I learned

- Check data quality before reporting numbers. Duplicates and messy labels change the results without causing any error.
- A query can run without errors and still give the wrong answer, so I check that the results make sense.
- How to use CTEs and window functions to compare a patient's visits.
- How to automate SQL reports with Python and save them as CSV files.
