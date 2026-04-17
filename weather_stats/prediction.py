from math import sqrt
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score

import pandas as pd
import numpy as np

def new_prediction(dataset, city, date):
    model, me = new_model(dataset, city)
    ts = pd.Timestamp(date)
    doy = int(ts.dayofyear)
    year = int(ts.year)
    sin_day = np.sin(2 * np.pi * doy / 365.25)
    cos_day = np.cos(2 * np.pi * doy / 365.25)

    pred = model.predict([[sin_day, cos_day, year]])[0]
    return float(pred), sqrt(me)

def new_model(dataset, city):
    city_col = f"{city}_temp_mean"
    df = dataset.get_data().select("DATE", city_col).toPandas()

    df["DATE"] = pd.to_datetime(df["DATE"], errors="coerce")
    df[city_col] = pd.to_numeric(df[city_col], errors="coerce")
    df = df.dropna(subset=["DATE", city_col])
    if df.empty:
        raise ValueError("No valid rows after parsing DATE and target")

    doy = df["DATE"].dt.dayofyear.astype(int)
    year = df["DATE"].dt.year.astype(int)
    # cyclic encoding for seasonality
    df["sin_day"] = np.sin(2 * np.pi * doy / 365.25)
    df["cos_day"] = np.cos(2 * np.pi * doy / 365.25)
    df["year"] = year

    X = df[["sin_day", "cos_day", "year"]].values
    y = df[city_col].values.astype(float)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, shuffle=True)

    # Model training
    model = LinearRegression()
    model.fit(X_train, y_train)

    # Prediction
    predictions = model.predict(X_test)
    me = mean_squared_error(y_test, predictions)
    # Check accuracy
    # print("MSE:", me, "R2:", r2_score(y_test, predictions))

    return model, me