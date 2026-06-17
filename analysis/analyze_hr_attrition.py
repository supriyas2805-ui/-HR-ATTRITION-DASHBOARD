# =============================================================================
# HR Attrition & Workforce Analytics  -  Data Cleaning + Analysis Engine
# Dataset: IBM HR Analytics Employee Attrition (1,470 employees)
# Produces: cleaned Power BI-ready files + a full findings report
# =============================================================================
import pandas as pd
import numpy as np
import os

# Repo root = parent of this script's folder (script lives in analysis/)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
RAW  = os.path.join(DATA, "HR_Attrition_raw.csv")

df = pd.read_csv(RAW)
print(f"Loaded raw data: {df.shape[0]} rows, {df.shape[1]} columns")

# -----------------------------------------------------------------------------
# 1. DATA CLEANING
# -----------------------------------------------------------------------------
# Drop constant / non-informative columns (single unique value across all rows)
constant_cols = [c for c in df.columns if df[c].nunique() == 1]
print("Constant columns dropped:", constant_cols)   # EmployeeCount, Over18, StandardHours
df = df.drop(columns=constant_cols)

# Data quality checks
assert df.duplicated().sum() == 0, "Unexpected duplicate rows"
assert df.isnull().sum().sum() == 0, "Unexpected missing values"
print("Duplicates:", df.duplicated().sum(), "| Missing values:", int(df.isnull().sum().sum()))

# -----------------------------------------------------------------------------
# 2. FEATURE ENGINEERING (grouping fields for the dashboard)
# -----------------------------------------------------------------------------
df["AttritionFlag"] = (df["Attrition"] == "Yes").astype(int)
df["AnnualIncome"]  = df["MonthlyIncome"] * 12

# Age groups
df["AgeGroup"] = pd.cut(df["Age"],
    bins=[17, 25, 35, 45, 55, 100],
    labels=["18-25", "26-35", "36-45", "46-55", "55+"])

# Tenure bands (years at company)
df["TenureBand"] = pd.cut(df["YearsAtCompany"],
    bins=[-1, 2, 5, 10, 100],
    labels=["0-2 yrs", "3-5 yrs", "6-10 yrs", "10+ yrs"])

# Income bands (monthly)
df["IncomeBand"] = pd.cut(df["MonthlyIncome"],
    bins=[0, 3000, 6000, 10000, 100000],
    labels=["<3K", "3K-6K", "6K-10K", "10K+"])

# -----------------------------------------------------------------------------
# 3. COST-OF-ATTRITION MODEL  (transparent, defensible assumptions)
#    Cost to replace an employee = Annual Salary x Replacement Multiplier.
#    Multiplier scales with seniority (recruiting + onboarding + lost
#    productivity rise with job level). Based on SHRM/Gallup ranges of
#    50%-200% of annual salary.
# -----------------------------------------------------------------------------
replacement_multiplier = {1: 0.50, 2: 0.75, 3: 1.00, 4: 1.50, 5: 2.00}
df["ReplacementCost"] = df["AnnualIncome"] * df["JobLevel"].map(replacement_multiplier)
# Cost is only incurred for employees who actually left
df["AttritionCost"] = df["ReplacementCost"] * df["AttritionFlag"]

# =============================================================================
# 4. ANALYSIS  -  every headline number for the dashboard / report
# =============================================================================
total       = len(df)
leavers     = int(df["AttritionFlag"].sum())
stayers     = total - leavers
attr_rate   = leavers / total * 100
total_cost  = df["AttritionCost"].sum()
avg_tenure  = df["YearsAtCompany"].mean()
avg_age     = df["Age"].mean()
avg_income  = df["MonthlyIncome"].mean()

def rate_by(col):
    g = df.groupby(col, observed=True)["AttritionFlag"].agg(["count", "sum"])
    g["AttritionRate%"] = (g["sum"] / g["count"] * 100).round(1)
    g = g.rename(columns={"count": "Headcount", "sum": "Leavers"})
    return g.sort_values("AttritionRate%", ascending=False)

report = []
def line(s=""):
    report.append(s); print(s)

line("=" * 70)
line("HR ATTRITION & WORKFORCE ANALYTICS  -  KEY FINDINGS")
line("=" * 70)
line(f"Total employees ............. {total:,}")
line(f"Employees who left .......... {leavers:,}")
line(f"Employees retained .......... {stayers:,}")
line(f"OVERALL ATTRITION RATE ...... {attr_rate:.1f}%")
line(f"Average age ................. {avg_age:.1f} yrs")
line(f"Average tenure ............. {avg_tenure:.1f} yrs")
line(f"Average monthly income ..... ${avg_income:,.0f}")
line(f"ESTIMATED COST OF ATTRITION  ${total_cost:,.0f}")
line(f"Avg cost per leaver ........ ${total_cost/leavers:,.0f}")
line("")

line("-- ATTRITION BY DEPARTMENT " + "-"*44)
line(rate_by("Department").to_string()); line("")

line("-- ATTRITION BY JOB ROLE " + "-"*46)
line(rate_by("JobRole").to_string()); line("")

line("-- ATTRITION BY AGE GROUP " + "-"*45)
line(rate_by("AgeGroup").to_string()); line("")

line("-- ATTRITION BY OVERTIME " + "-"*46)
line(rate_by("OverTime").to_string()); line("")

line("-- ATTRITION BY TENURE BAND " + "-"*43)
line(rate_by("TenureBand").to_string()); line("")

line("-- ATTRITION BY INCOME BAND " + "-"*43)
line(rate_by("IncomeBand").to_string()); line("")

line("-- ATTRITION BY JOB LEVEL " + "-"*45)
line(rate_by("JobLevel").to_string()); line("")

line("-- ATTRITION BY MARITAL STATUS " + "-"*40)
line(rate_by("MaritalStatus").to_string()); line("")

line("-- ATTRITION BY WORK-LIFE BALANCE (1=Bad..4=Best) " + "-"*21)
line(rate_by("WorkLifeBalance").to_string()); line("")

# -----------------------------------------------------------------------------
# 5. TOP DRIVERS  -  correlation of numeric features with attrition
# -----------------------------------------------------------------------------
# Exclude cost fields that are derived from the attrition flag (avoid circularity)
num = df.select_dtypes(include=[np.number]).drop(
    columns=["EmployeeNumber", "AttritionCost", "ReplacementCost"])
corr = num.corr(numeric_only=True)["AttritionFlag"].drop("AttritionFlag")
corr = corr.reindex(corr.abs().sort_values(ascending=False).index)
line("-- TOP NUMERIC CORRELATIONS WITH ATTRITION " + "-"*27)
line(corr.head(12).round(3).to_string()); line("")

# =============================================================================
# 6. EXPORT POWER BI-READY FILES
# =============================================================================
clean_csv  = os.path.join(DATA, "HR_Attrition_clean.csv")
clean_xlsx = os.path.join(DATA, "HR_Attrition_clean.xlsx")
df.to_csv(clean_csv, index=False)

with pd.ExcelWriter(clean_xlsx, engine="openpyxl") as xl:
    df.to_excel(xl, sheet_name="HR_Data", index=False)
    rate_by("Department").to_excel(xl, sheet_name="By_Department")
    rate_by("JobRole").to_excel(xl, sheet_name="By_JobRole")
    rate_by("AgeGroup").to_excel(xl, sheet_name="By_AgeGroup")
    rate_by("OverTime").to_excel(xl, sheet_name="By_OverTime")
    rate_by("TenureBand").to_excel(xl, sheet_name="By_Tenure")
    rate_by("IncomeBand").to_excel(xl, sheet_name="By_Income")
    summary = pd.DataFrame({
        "Metric": ["Total Employees", "Leavers", "Retained", "Attrition Rate %",
                   "Avg Age", "Avg Tenure (yrs)", "Avg Monthly Income",
                   "Cost of Attrition", "Avg Cost per Leaver"],
        "Value": [total, leavers, stayers, round(attr_rate, 1),
                  round(avg_age, 1), round(avg_tenure, 1), round(avg_income, 0),
                  round(total_cost, 0), round(total_cost/leavers, 0)]})
    summary.to_excel(xl, sheet_name="KPI_Summary", index=False)

with open(os.path.join(ROOT, "FINDINGS.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(str(r) for r in report))

print("\nEXPORTED:")
print(" -", clean_csv)
print(" -", clean_xlsx)
print(" - FINDINGS.txt")
print("\nDone.")
