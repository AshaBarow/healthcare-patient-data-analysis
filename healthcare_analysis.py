"""
Healthcare Patient Data Analysis (2025 Sample Dataset)
End-to-End Data Auditing, Cleaning, Exploratory Analysis, and Visualization.

Author: Asho Mohamed Barow
Tools: Python (Pandas, NumPy, Matplotlib, OpenPyXL)
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


def load_raw_data(file_path: str, sheet_name: str = "Raw Data") -> pd.DataFrame:
    """Load the core patient columns from the raw Excel sheet."""
    df = pd.read_excel(file_path, sheet_name=sheet_name)
    core_cols = [
        "Patient ID", "Age", "Gender", "Department", "Diagnosis",
        "Admission Date", "Discharge Date", "Length of Stay",
        "Treatment Cost (USD)", "Payment Method", "Outcome", "Age Group "
    ]
    df = df[core_cols].copy()
    df.columns = [col.strip() for col in df.columns]
    return df


def audit_data(df: pd.DataFrame) -> dict:
    """Identify data quality issues before cleaning."""
    empty_rows = int(df["Patient ID"].isna().sum())
    df_non_empty = df.dropna(subset=["Patient ID"]).copy()

    for col in ["Gender", "Department", "Diagnosis", "Payment Method", "Outcome", "Age Group"]:
        df_non_empty[col] = df_non_empty[col].apply(
            lambda x: np.nan if pd.isna(x) or str(x).strip() == "" else str(x).strip()
        )

    missing_summary = df_non_empty.isnull().sum()
    missing_rows = df_non_empty[df_non_empty.isnull().any(axis=1)][
        ["Patient ID", "Department", "Diagnosis", "Treatment Cost (USD)", "Payment Method"]
    ]
    peds = df_non_empty[df_non_empty["Department"] == "Pediatrics"]
    peds_over_18 = int((peds["Age"] >= 18).sum())

    return {
        "raw_row_count": len(df),
        "empty_rows": empty_rows,
        "missing_summary": missing_summary[missing_summary > 0],
        "missing_rows": missing_rows,
        "peds_total": len(peds),
        "peds_over_18": peds_over_18,
    }


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Remove empty trailing rows, trim whitespace, and flag anomalies without fabricating values."""
    clean = df.dropna(subset=["Patient ID"]).copy()
    text_cols = ["Patient ID", "Gender", "Department", "Diagnosis", "Payment Method", "Outcome", "Age Group"]
    for col in text_cols:
        clean[col] = clean[col].apply(
            lambda x: np.nan if pd.isna(x) or str(x).strip() == "" else str(x).strip()
        )

    clean["Age"] = clean["Age"].astype(int)
    clean["Length of Stay"] = (clean["Discharge Date"] - clean["Admission Date"]).dt.days
    clean["Admission Month"] = clean["Admission Date"].dt.to_period("M").astype(str)

    flags = []
    for _, row in clean.iterrows():
        row_flags = []
        if pd.isna(row["Diagnosis"]):
            row_flags.append("Missing Diagnosis")
        if pd.isna(row["Treatment Cost (USD)"]):
            row_flags.append("Missing Cost")
        if pd.isna(row["Payment Method"]):
            row_flags.append("Missing Payment Method")
        if row["Department"] == "Pediatrics" and row["Age"] >= 18:
            row_flags.append("Pediatrics Age >= 18")
        flags.append("; ".join(row_flags) if row_flags else "OK")
    clean["Data Quality Flag"] = flags

    return clean.reset_index(drop=True)


def run_analysis(df: pd.DataFrame) -> dict:
    """Compute core KPIs, grouped breakdowns, and correlation."""
    kpis = {
        "total_patients": len(df),
        "average_age": round(df["Age"].mean(), 2),
        "total_cost": round(df["Treatment Cost (USD)"].sum(), 2),
        "average_cost": round(df["Treatment Cost (USD)"].mean(), 2),
        "avg_length_of_stay": round(df["Length of Stay"].mean(), 2),
        "los_cost_correlation": round(df["Length of Stay"].corr(df["Treatment Cost (USD)"]), 3),
    }

    dept_summary = (
        df.groupby("Department")
        .agg(
            Patients=("Patient ID", "count"),
            Total_Cost=("Treatment Cost (USD)", "sum"),
            Avg_Cost=("Treatment Cost (USD)", "mean"),
            Avg_LOS=("Length of Stay", "mean"),
        )
        .round(2)
        .sort_values("Avg_Cost", ascending=False)
    )

    monthly_summary = (
        df.groupby("Admission Month")
        .agg(
            Patients=("Patient ID", "count"),
            Total_Cost=("Treatment Cost (USD)", "sum"),
            Avg_Cost=("Treatment Cost (USD)", "mean"),
        )
        .round(2)
        .sort_index()
    )

    diag_summary = (
        df.groupby("Diagnosis")
        .agg(
            Patients=("Patient ID", "count"),
            Total_Cost=("Treatment Cost (USD)", "sum"),
            Avg_Cost=("Treatment Cost (USD)", "mean"),
            Avg_LOS=("Length of Stay", "mean"),
        )
        .round(2)
        .sort_values("Avg_Cost", ascending=False)
    )

    outcome_summary = (
        df.groupby("Outcome")
        .agg(Patients=("Patient ID", "count"), Avg_Cost=("Treatment Cost (USD)", "mean"))
        .round(2)
        .sort_values("Patients", ascending=False)
    )
    outcome_summary["Share_Pct"] = (outcome_summary["Patients"] / len(df) * 100).round(1)

    return {
        "kpis": kpis,
        "dept_summary": dept_summary,
        "monthly_summary": monthly_summary,
        "diag_summary": diag_summary,
        "outcome_summary": outcome_summary,
    }


def create_charts(results: dict, output_prefix: str = "chart") -> None:
    """Generate and save portfolio-ready Matplotlib charts."""
    teal = "#0F766E"
    cobalt = "#1D4ED8"
    slate = "#64748B"

    # 1. Average Cost by Department
    dept = results["dept_summary"].sort_values("Avg_Cost", ascending=True)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    colors = [teal if name == "Surgery" else cobalt if name == "Cardiology" else slate for name in dept.index]
    dept["Avg_Cost"].plot(kind="barh", color=colors, ax=ax)
    ax.axvline(results["kpis"]["average_cost"], color="#0B1220", linestyle="--", linewidth=1.2,
               label=f"Overall Avg: ${results['kpis']['average_cost']:.2f}")
    ax.set_title("Average Treatment Cost by Department (USD)", fontweight="bold")
    ax.set_xlabel("Average Cost (USD)")
    ax.legend()
    plt.tight_layout()
    plt.savefig(f"{output_prefix}_department_cost.png", dpi=150)
    plt.close()

    # 2. Monthly Total Treatment Cost Trend
    monthly = results["monthly_summary"]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(monthly.index, monthly["Total_Cost"], marker="o", color=teal, linewidth=2.2)
    ax.fill_between(monthly.index, monthly["Total_Cost"], color=teal, alpha=0.1)
    ax.set_title("Monthly Total Treatment Cost (2025)", fontweight="bold")
    ax.set_ylabel("Total Cost (USD)")
    ax.set_xlabel("Admission Month")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f"{output_prefix}_monthly_trend.png", dpi=150)
    plt.close()

    # 3. Length of Stay vs Average Cost by Diagnosis
    diag = results["diag_summary"]
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.scatter(diag["Avg_LOS"], diag["Avg_Cost"], s=diag["Patients"] * 10, color=teal, alpha=0.8)
    for name, row in diag.iterrows():
        ax.annotate(f"{name} ({int(row['Patients'])})", (row["Avg_LOS"], row["Avg_Cost"]),
                    textcoords="offset points", xytext=(6, 4), fontsize=9)
    ax.set_title("Average Length of Stay vs. Treatment Cost by Diagnosis", fontweight="bold")
    ax.set_xlabel("Average Length of Stay (Days)")
    ax.set_ylabel("Average Treatment Cost (USD)")
    plt.tight_layout()
    plt.savefig(f"{output_prefix}_diagnosis_cost_los.png", dpi=150)
    plt.close()

    # 4. Patient Volume by Outcome
    outcome = results["outcome_summary"].sort_values("Patients", ascending=True)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    outcome["Patients"].plot(kind="barh", color=cobalt, ax=ax)
    ax.set_title("Patient Volume by Outcome", fontweight="bold")
    ax.set_xlabel("Number of Patients")
    plt.tight_layout()
    plt.savefig(f"{output_prefix}_outcomes.png", dpi=150)
    plt.close()


if __name__ == "__main__":
    DATA_FILE = "Healthcare_Patient_Analysis_Project.End.xlsx"
    raw_df = load_raw_data(DATA_FILE)
    audit = audit_data(raw_df)
    print("=== DATA QUALITY AUDIT ===")
    print(f"Raw rows: {audit['raw_row_count']} | Empty rows removed: {audit['empty_rows']}")
    print(f"Pediatrics patients aged 18+: {audit['peds_over_18']} / {audit['peds_total']}")
    print(audit["missing_rows"].to_string(index=False))

    clean_df = clean_data(raw_df)
    results = run_analysis(clean_df)
    print("\n=== OVERALL KPIs ===")
    for k, v in results["kpis"].items():
        print(f"{k}: {v}")

    print("\n=== DEPARTMENT SUMMARY ===")
    print(results["dept_summary"].to_string())

    print("\n=== MONTHLY SUMMARY ===")
    print(results["monthly_summary"].to_string())

    print("\n=== DIAGNOSIS SUMMARY ===")
    print(results["diag_summary"].to_string())

    print("\n=== OUTCOME SUMMARY ===")
    print(results["outcome_summary"].to_string())

    create_charts(results)
    clean_df.to_csv("healthcare_patients_cleaned.csv", index=False)
    print("\nSaved cleaned dataset and 4 portfolio charts.")
