import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
import xgboost as xgb
import shap

df = pd.read_csv("prepared_dataset.csv")

y_log = df["log_sold_price"]
strata = df["type_CONDO"].astype(str) + "_" + df["type_SINGLE_FAMILY"].astype(str)
X = df.drop(columns=["log_sold_price"])

X_train, X_test, y_log_train, y_log_test = train_test_split(
    X, y_log, test_size=0.2, random_state=42, stratify=strata
)

# recover the original type category for the test rows, purely to group
# SHAP values afterwards - never used as a model input
def type_of(row):
    if row["type_CONDO"] == 1:
        return "CONDO"
    if row["type_SINGLE_FAMILY"] == 1:
        return "SINGLE_FAMILY"
    return "APARTMENT"

test_types = X_test.apply(type_of, axis=1)

models = {
    "Linear Regression": LinearRegression(),
    "Random Forest": RandomForestRegressor(random_state=42),
    "XGBoost": xgb.XGBRegressor(random_state=42),
}

results = {}

for name, model in models.items():
    model.fit(X_train, y_log_train)

    if name == "Linear Regression":
        explainer = shap.LinearExplainer(model, X_train)
    else:
        explainer = shap.TreeExplainer(model)

    shap_values = explainer(X_test)
    shap_abs = np.abs(shap_values.values)
    shap_df = pd.DataFrame(shap_abs, columns=X_test.columns, index=X_test.index)

    for ptype in ["CONDO", "SINGLE_FAMILY", "APARTMENT"]:
        mask = test_types == ptype
        mean_importance = shap_df[mask].mean().sort_values(ascending=False)
        results[(name, ptype)] = mean_importance

for (name, ptype), importance in results.items():
    n = (test_types == ptype).sum()
    print(f"\n=== {name} — {ptype} (n={n}) ===")
    print(importance.to_string())
