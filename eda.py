import matplotlib
matplotlib.use("Agg")

import pandas as pd
import matplotlib.pyplot as plt
from database import get_connection


def generate_sales_chart():

    conn = get_connection()

    query = """
    SELECT
        sale_date,
        quantity_sold
    FROM sales
    """

    df = pd.read_sql(query, conn)

    conn.close()

    if df.empty:
        return

    df["sale_date"] = pd.to_datetime(df["sale_date"])
    df["month"] = df["sale_date"].dt.month

    monthly_sales = df.groupby("month")["quantity_sold"].sum()

    plt.figure(figsize=(8,4))

    monthly_sales.plot(kind="bar")

    plt.title("Monthly Sales Analysis")
    plt.xlabel("Month")
    plt.ylabel("Quantity Sold")

    plt.tight_layout()

    plt.savefig("static/images/product_sales.png")

    plt.close()


def generate_sales_trend():

    conn = get_connection()

    query = """
    SELECT
        sale_date,
        quantity_sold
    FROM sales
    """

    df = pd.read_sql(query, conn)

    conn.close()

    if df.empty:
        return

    df["sale_date"] = pd.to_datetime(df["sale_date"])

    daily_sales = df.groupby("sale_date")["quantity_sold"].sum()

    plt.figure(figsize=(8,4))

    plt.plot(
        daily_sales.index,
        daily_sales.values,
        marker="o"
    )

    plt.title("Daily Sales Trend")
    plt.xlabel("Sale Date")
    plt.ylabel("Quantity Sold")

    plt.xticks(rotation=45)

    plt.tight_layout()

    plt.savefig("static/images/sales_trend.png")

    plt.close()