# Healthcare Patient Data Analysis (2025)

### End-to-End Data Auditing, Cleaning, Exploratory Analysis, and Visualization

**Author:** Asho Mohamed Barow

**Tools:** Python, Pandas, NumPy, Matplotlib, OpenPyXL

## Project Overview

This project focuses on analyzing a sample healthcare patient dataset containing 250 patient records.

The goal is to examine data quality, clean inconsistencies, calculate key performance indicators (KPIs), explore healthcare trends, and communicate findings through data visualizations.

## Project Objectives

- Audit the dataset and identify missing values.
- Clean and prepare patient records for analysis.
- Identify potential data quality anomalies.
- Calculate key healthcare performance indicators.
- Analyze treatment costs across hospital departments.
- Explore monthly admission and treatment cost trends.
- Examine patient outcomes and diagnosis patterns.
- Visualize analytical findings using Matplotlib.

## Tools and Technologies

- **Python:** Main programming language.
- **Pandas:** Data manipulation and analysis.
- **NumPy:** Numerical operations and missing-value handling.
- **Matplotlib:** Data visualization.
- **OpenPyXL:** Excel file handling.

## Key Findings

- Total patient records: 250.
- Total treatment cost: $121,998.05.
- Average treatment cost: $489.95.
- Average length of stay: 4.22 days.
- Correlation between length of stay and treatment cost: approximately 0.696.

## Project Workflow

1. Data loading
2. Data quality auditing
3. Data cleaning
4. Exploratory data analysis
5. KPI calculations
6. Data visualization
7. Exporting cleaned data

## Visualizations

The project generates four visualizations:

1. Average Treatment Cost by Department.
2. Monthly Total Treatment Cost Trend.
3. Length of Stay vs. Average Cost by Diagnosis.
4. Patient Volume by Outcome.

## How to Run the Project

Install the required libraries:

```bash
pip install pandas numpy matplotlib openpyxl
```

Place the Excel dataset in the same directory as the Python script.

Run:

```bash
python healthcare_analysis.py
```

The script generates four charts and exports a cleaned CSV dataset.

## Project Files

- `healthcare_analysis.py` — Python source code.
- `README.md` — Project documentation.
- `Healthcare_Patient_Analysis_Project.End.xlsx` — Input dataset (when included).

## Note

This project uses a sample healthcare dataset for educational and portfolio purposes. It is not intended for clinical decision-making.

## Author

**Asho Mohamed Barow**

Nursing Student | Aspiring Data Analyst

Interested in Python, Data Analytics, and Artificial Intelligence.
