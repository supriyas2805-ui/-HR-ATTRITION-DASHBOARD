# =============================================================================
# Predictive Model — Will an employee leave?
# Logistic Regression on the IBM HR Analytics dataset.
# Reports accuracy, precision/recall, ROC-AUC, and the strongest drivers.
# =============================================================================
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import (classification_report, roc_auc_score,
                             confusion_matrix, RocCurveDisplay)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
df = pd.read_csv(os.path.join(ROOT, "data", "HR_Attrition_clean.csv"))

# -----------------------------------------------------------------------------
# Target + features
# -----------------------------------------------------------------------------
y = (df["Attrition"] == "Yes").astype(int)

# Drop leakage / non-predictive columns (engineered cost fields derive from target)
drop_cols = ["Attrition", "AttritionFlag", "AttritionCost", "ReplacementCost",
             "EmployeeNumber", "AnnualIncome",
             "AgeGroup", "TenureBand", "IncomeBand"]
X = df.drop(columns=[c for c in drop_cols if c in df.columns])

cat_cols = X.select_dtypes(include=["object"]).columns.tolist()
num_cols = X.select_dtypes(include=[np.number]).columns.tolist()

pre = ColumnTransformer([
    ("num", StandardScaler(), num_cols),
    ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
])

# class_weight balances the 84/16 class imbalance so the model actually
# learns to identify leavers, not just predict "stays" every time.
model = Pipeline([
    ("pre", pre),
    ("clf", LogisticRegression(max_iter=2000, class_weight="balanced")),
])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y)

model.fit(X_train, y_train)
proba = model.predict_proba(X_test)[:, 1]
pred = model.predict(X_test)

auc = roc_auc_score(y_test, proba)
print("=" * 60)
print("ATTRITION PREDICTION MODEL — Logistic Regression")
print("=" * 60)
print(f"Test set: {len(y_test)} employees")
print(f"ROC-AUC: {auc:.3f}")
print("\nClassification report (1 = left):")
print(classification_report(y_test, pred, target_names=["Stayed", "Left"]))
print("Confusion matrix [[TN FP] [FN TP]]:")
print(confusion_matrix(y_test, pred))

# -----------------------------------------------------------------------------
# Strongest drivers (logistic-regression coefficients)
# -----------------------------------------------------------------------------
feat_names = (num_cols +
    model.named_steps["pre"].named_transformers_["cat"]
         .get_feature_names_out(cat_cols).tolist())
coefs = model.named_steps["clf"].coef_[0]
imp = pd.Series(coefs, index=feat_names).sort_values(key=abs, ascending=False)

print("\nTop 12 drivers (positive = raises attrition risk):")
print(imp.head(12).round(3).to_string())

# Chart: top 12 drivers
CH = os.path.join(ROOT, "charts")
top = imp.head(12).iloc[::-1]
colors = ["#C0392B" if v > 0 else "#2E86AB" for v in top.values]
fig, ax = plt.subplots(figsize=(7, 4.6), dpi=150)
ax.barh(top.index, top.values, color=colors)
ax.axvline(0, color="#444", lw=0.8)
ax.set_title("What drives attrition? (Logistic Regression coefficients)",
             fontweight="bold", color="#1F3B57")
ax.set_xlabel("← lowers risk      raises risk →")
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(CH, "model_drivers.png"), bbox_inches="tight")
print("\nSaved chart: charts/model_drivers.png")

# Chart: ROC curve
fig2, ax2 = plt.subplots(figsize=(5, 4.4), dpi=150)
RocCurveDisplay.from_predictions(y_test, proba, ax=ax2, name="Logistic Regression")
ax2.set_title(f"ROC Curve (AUC = {auc:.2f})", fontweight="bold", color="#1F3B57")
fig2.tight_layout()
fig2.savefig(os.path.join(CH, "model_roc.png"), bbox_inches="tight")
print("Saved chart: charts/model_roc.png")
print("\nDone.")
