# Generate chart images for the HR Attrition report
import pandas as pd, numpy as np, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Repo root = parent of this script's folder (script lives in analysis/)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
df = pd.read_csv(os.path.join(ROOT, "data", "HR_Attrition_clean.csv"))
CH = os.path.join(ROOT, "charts"); os.makedirs(CH, exist_ok=True)

NAVY="#1F3B57"; RED="#C0392B"; TEAL="#2E86AB"; GREY="#95A5A6"
plt.rcParams.update({"font.size":11,"font.family":"DejaVu Sans","axes.edgecolor":"#888"})

def rate_by(col, order=None):
    g = df.groupby(col, observed=True)["AttritionFlag"].mean()*100
    if order is not None: g = g.reindex(order)
    return g

def bar(series, title, fname, color=TEAL, horizontal=False, fmt="{:.1f}%"):
    fig, ax = plt.subplots(figsize=(6.2,3.4), dpi=150)
    if horizontal:
        s = series.sort_values()
        ax.barh(s.index.astype(str), s.values, color=color)
        for i,v in enumerate(s.values): ax.text(v+0.4, i, fmt.format(v), va="center", fontsize=9)
        ax.set_xlabel("Attrition Rate (%)")
        ax.set_xlim(0, max(s.values)*1.18)
    else:
        s = series
        bars = ax.bar(s.index.astype(str), s.values, color=color)
        for b,v in zip(bars, s.values): ax.text(b.get_x()+b.get_width()/2, v+0.4, fmt.format(v), ha="center", fontsize=9)
        ax.set_ylabel("Attrition Rate (%)")
        ax.set_ylim(0, max(s.values)*1.18)
    ax.set_title(title, fontweight="bold", color=NAVY)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    fig.tight_layout(); fig.savefig(os.path.join(CH,fname), bbox_inches="tight"); plt.close(fig)
    print("saved", fname)

# 1. Department
bar(rate_by("Department"), "Attrition Rate by Department", "dept.png", color=TEAL)
# 2. Job Role (horizontal, sorted)
bar(rate_by("JobRole"), "Attrition Rate by Job Role", "role.png", color=NAVY, horizontal=True)
# 3. Age group
bar(rate_by("AgeGroup", ["18-25","26-35","36-45","46-55","55+"]), "Attrition Rate by Age Group", "age.png", color=TEAL)
# 4. Overtime
bar(rate_by("OverTime", ["No","Yes"]), "Attrition Rate by Overtime", "overtime.png", color=RED)
# 5. Tenure
bar(rate_by("TenureBand", ["0-2 yrs","3-5 yrs","6-10 yrs","10+ yrs"]), "Attrition Rate by Tenure", "tenure.png", color=RED)
# 6. Income
bar(rate_by("IncomeBand", ["<3K","3K-6K","6K-10K","10K+"]), "Attrition Rate by Income Band", "income.png", color=RED)

# 7. Donut: overall attrition
fig, ax = plt.subplots(figsize=(4.2,3.4), dpi=150)
vals = [df["AttritionFlag"].sum(), (df["AttritionFlag"]==0).sum()]
ax.pie(vals, labels=["Left (16.1%)","Stayed (83.9%)"], colors=[RED, "#BDC3C7"],
       autopct=lambda p:f"{int(round(p/100*sum(vals)))}", startangle=90,
       wedgeprops=dict(width=0.42, edgecolor="white"))
ax.set_title("Overall Attrition (1,470 employees)", fontweight="bold", color=NAVY)
fig.tight_layout(); fig.savefig(os.path.join(CH,"donut.png"), bbox_inches="tight"); plt.close(fig)
print("saved donut.png")
print("All charts done.")
