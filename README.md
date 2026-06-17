# HR-ATTRITION-DASHBOARD

A data-driven analysis of employee turnover and its business impact, built with **Power BI**, **DAX** and **Python**, using the IBM HR Analytics dataset (1,470 employees).

> **Goal:** Identify *who* is leaving, *why*, and *what it costs* — then turn that into a focused, evidence-based retention strategy delivered through an interactive dashboard.

**Author:** Supriya S · [LinkedIn](https://www.linkedin.com/in/supriya-s-b29a3339a) · [supriyas2805@gmail.com](mailto:supriyas2805@gmail.com)

---

## Key Results

| Metric | Value |
|--------|-------|
| Employees analysed | **1,470** |
| Overall attrition rate | **16.1%** (237 left) |
| Estimated cost of attrition | **≈ $12.05 million** (~$50,840 per leaver) |
| Highest-risk role | **Sales Representative — 39.8%** |
| Single strongest driver | **Overtime — 30.5% vs 10.4%** |

### The three strongest drivers of attrition
1. **Overtime** — employees working overtime leave **~3× more often** (30.5% vs 10.4%)
2. **Early tenure** — **29.8%** of employees leave in their first 0–2 years
3. **Low income** — the lowest pay band (<3K) leaves at **28.6%**

---

## Dashboard Visuals

**All key charts at a glance**

![Dashboard overview](<charts/dashboard overview.png>)

<details>
<summary>View each chart individually</summary>

**Overall attrition**

![Overall attrition](charts/donut.png)

**Attrition by department & job role**

![By department](charts/dept.png)
![By job role](charts/role.png)

**The "big three" drivers — overtime, tenure, income**

![Overtime](charts/overtime.png)
![Tenure](charts/tenure.png)
![Income](charts/income.png)

**Attrition by age group**

![Age group](charts/age.png)

</details>

---

## Recommendations
1. **Manage overtime aggressively** in Sales and R&D — it is the strongest driver of attrition.
2. **Strengthen first-two-year onboarding** with structured 30/60/90-day check-ins and mentoring.
3. **Review entry-level compensation**, especially for Sales Representatives (39.8% attrition).
4. **Target high-risk segments** — young, single, junior employees in Sales.
5. **Monitor continuously** using the Power BI dashboard as a live tracking tool.

---

## Repository Structure

```
.
├── dashboard/   HR_Attrition_Dashboard.pbix   – interactive Power BI dashboard
├── analysis/    analyze_hr_attrition.py        – data cleaning + analysis (Python/pandas)
│               make_charts.py                 – chart generation (matplotlib)
│               DAX_Measures.txt               – all DAX measures used in the dashboard
├── data/        HR_Attrition_raw.csv           – original IBM HR Analytics dataset
│               HR_Attrition_clean.csv         – cleaned, analysis-ready dataset
├── charts/      *.png                          – chart images shown in this README
└── README.md
```

---

## How to Reproduce

```bash
# 1. Run the analysis (cleans data, computes metrics, exports clean CSV)
python analysis/analyze_hr_attrition.py

# 2. Generate the chart images
python analysis/make_charts.py
```

Then open `dashboard/HR_Attrition_Dashboard.pbix` in **Power BI Desktop**.

---

## Methodology Notes
- Removed 3 constant, non-informative columns (`EmployeeCount`, `Over18`, `StandardHours`).
- Verified data quality: **0 missing values, 0 duplicates**.
- Engineered grouping fields: `AgeGroup`, `TenureBand`, `IncomeBand`, `AttritionFlag`, `AnnualIncome`.
- **Cost model:** replacement cost = annual salary × a seniority-scaled multiplier
  (0.50× at Job Level 1 up to 2.00× at Level 5), consistent with widely cited
  SHRM / Gallup ranges of 50–200% of annual salary. Charged only for employees who left.

---

**Tools:** Power BI · DAX · Python (pandas, matplotlib)
**Dataset:** IBM HR Analytics Employee Attrition (public, via Kaggle)
