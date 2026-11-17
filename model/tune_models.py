import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, KFold
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error, mean_absolute_percentage_error
from sklearn.ensemble import RandomForestRegressor
import xgboost as xgb
import optuna

optuna.logging.set_verbosity(optuna.logging.WARNING)

df = pd.read_csv("prepared_dataset.csv")
X = df.drop(columns=["log_sold_price"])
y_log = df["log_sold_price"]
strata = df["type_CONDO"].astype(str) + "_" + df["type_SINGLE_FAMILY"].astype(str)

X_train, X_test, y_log_train, y_log_test = train_test_split(
    X, y_log, test_size=0.2, random_state=42, stratify=strata
)
y_test_dollar = np.exp(y_log_test)


def evaluate(model, label):
    model.fit(X_train, y_log_train)
    preds_dollar = np.exp(model.predict(X_test))
    r2 = r2_score(y_test_dollar, preds_dollar)
    rmse = np.sqrt(mean_squared_error(y_test_dollar, preds_dollar))
    mae = mean_absolute_error(y_test_dollar, preds_dollar)
    mape = mean_absolute_percentage_error(y_test_dollar, preds_dollar) * 100
    print(f"{label}: R2={r2:.4f}, RMSE={rmse:,.0f}, MAE={mae:,.0f}, MAPE={mape:.2f}%")


def cv_rmse(model_cls, params):
    kf = KFold(n_splits=4, shuffle=True, random_state=42)
    scores = []
    for tr_idx, val_idx in kf.split(X_train):
        model = model_cls(**params)
        model.fit(X_train.iloc[tr_idx], y_log_train.iloc[tr_idx])
        preds = model.predict(X_train.iloc[val_idx])
        scores.append(np.sqrt(mean_squared_error(y_log_train.iloc[val_idx], preds)))
    return np.mean(scores)


# --- Random Forest tuning ---
def rf_objective(trial):
    params = {
        "n_estimators": trial.suggest_int("n_estimators", 100, 800),
        "max_depth": trial.suggest_int("max_depth", 4, 30),
        "min_samples_split": trial.suggest_int("min_samples_split", 2, 20),
        "min_samples_leaf": trial.suggest_int("min_samples_leaf", 1, 10),
        "max_features": trial.suggest_float("max_features", 0.3, 1.0),
        "random_state": 42,
        "n_jobs": -1,
    }
    return cv_rmse(RandomForestRegressor, params)


print("Tuning Random Forest...")
rf_study = optuna.create_study(direction="minimize")
rf_study.optimize(rf_objective, n_trials=30, show_progress_bar=False)
print("Best RF params:", rf_study.best_params)

best_rf_params = dict(rf_study.best_params)
best_rf_params.update({"random_state": 42, "n_jobs": -1})
rf_tuned = RandomForestRegressor(**best_rf_params)
evaluate(rf_tuned, "Random Forest (tuned)")

# --- XGBoost tuning ---
def xgb_objective(trial):
    params = {
        "n_estimators": trial.suggest_int("n_estimators", 200, 1000),
        "max_depth": trial.suggest_int("max_depth", 3, 10),
        "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.3, log=True),
        "subsample": trial.suggest_float("subsample", 0.5, 1.0),
        "colsample_bytree": trial.suggest_float("colsample_bytree", 0.5, 1.0),
        "min_child_weight": trial.suggest_int("min_child_weight", 1, 10),
        "reg_alpha": trial.suggest_float("reg_alpha", 1e-3, 10.0, log=True),
        "reg_lambda": trial.suggest_float("reg_lambda", 1e-3, 10.0, log=True),
        "random_state": 42,
        "n_jobs": -1,
    }
    return cv_rmse(xgb.XGBRegressor, params)


print("\nTuning XGBoost...")
xgb_study = optuna.create_study(direction="minimize")
xgb_study.optimize(xgb_objective, n_trials=30, show_progress_bar=False)
print("Best XGBoost params:", xgb_study.best_params)

best_xgb_params = dict(xgb_study.best_params)
best_xgb_params.update({"random_state": 42, "n_jobs": -1})
xgb_tuned = xgb.XGBRegressor(**best_xgb_params)
evaluate(xgb_tuned, "XGBoost (tuned)")
