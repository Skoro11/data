import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error, mean_absolute_percentage_error
import xgboost as xgb

from prepare_data import load_data

X_train, X_test, y_log_train, y_log_test = load_data()

y_test_dollar = np.exp(y_log_test)

models = {
    "Linear Regression": LinearRegression(),
    "Random Forest (default)": RandomForestRegressor(random_state=42),
    "XGBoost (default)": xgb.XGBRegressor(random_state=42),
}

for name, model in models.items():
    model.fit(X_train, y_log_train)
    preds_log = model.predict(X_test)
    preds_dollar = np.exp(preds_log)

    r2 = r2_score(y_test_dollar, preds_dollar)
    rmse = np.sqrt(mean_squared_error(y_test_dollar, preds_dollar))
    mae = mean_absolute_error(y_test_dollar, preds_dollar)
    mape = mean_absolute_percentage_error(y_test_dollar, preds_dollar) * 100

    print(f"{name}: R2={r2:.4f}, RMSE={rmse:,.0f}, MAE={mae:,.0f}, MAPE={mape:.2f}%")
