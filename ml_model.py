import pandas as pd
from database import get_connection

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error
from sklearn.metrics import r2_score


def predict_demand():

    conn = get_connection()

    query = """
    SELECT
        product_id,
        quantity_sold,
        sale_date
    FROM sales
    """

    df = pd.read_sql(query, conn)

    conn.close()


    if len(df) < 5:
        return {
            "prediction": "Not enough sales data",
            "mae": "-",
            "rmse": "-",
            "r2": "-"
        }


    # Date conversion
    df["sale_date"] = pd.to_datetime(df["sale_date"])


    # Feature creation
    df["month"] = df["sale_date"].dt.month
    df["day"] = df["sale_date"].dt.day


    X = df[
        [
            "product_id",
            "month",
            "day"
        ]
    ]

    y = df["quantity_sold"]


    # Model
    model = RandomForestRegressor(
        n_estimators=100,
        random_state=42
    )


    model.fit(X, y)


    # Prediction on existing data
    prediction = model.predict(X)


    # Evaluation
    mae = mean_absolute_error(
        y,
        prediction
    )

    rmse = mean_squared_error(
        y,
        prediction
    ) ** 0.5

    r2 = r2_score(
        y,
        prediction
    )


    # Product-wise prediction

    predictions = []


    conn = get_connection()
    cursor = conn.cursor()


    cursor.execute("""
    SELECT id, product_name, quantity
    FROM products
    """)


    products = cursor.fetchall()


    cursor.close()
    conn.close()


    for product_id, product_name, quantity in products:

        future = pd.DataFrame({
            "product_id": [product_id],
            "month": [8],
            "day": [1]
        })


        demand = model.predict(future)[0]
        if quantity < 10 and demand > 10:
          priority = "🔴High"

        elif quantity < 20 and demand > 5:
          priority = "🟡Medium"

        else:
          priority = "🟢Low"


        predictions.append({
           "product_id": product_id,
           "name": product_name,
           "demand": round(float(demand), 2),
           "priority": priority
        })


    return {
        "prediction": predictions,
        "mae": round(mae, 2),
        "rmse": round(rmse, 2),
        "r2": round(r2, 2)
    }