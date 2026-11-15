import numpy as np
import pandas as pd


FEATURES = [
    "sqft", "beds", "baths", "latitude", "longitude", "dist_to_cbd_km",
    "dist_to_subway_km", "dist_to_park_km", "median_income", "pm2_5",
    "mean_felony", "sale_year", "age",
]

df = pd.read_csv("final_dataset_clean.csv")

X = df[FEATURES].copy()
X = pd.get_dummies(X.join(df["type"]), columns=["type"], drop_first=True)

# log-transform the target: sale prices are right-skewed, and training
# on log(price) stabilizes variance and keeps large errors on expensive
# listings from dominating the loss the way raw-dollar MSE would
X["log_sold_price"] = np.log(df["sold_price"])

X.to_csv("prepared_dataset.csv", index=False)
print(f"Wrote {len(X)} rows, {len(X.columns)} columns to {"prepared_dataset.csv"}")
print(f"Columns: {list(X.columns)}")
