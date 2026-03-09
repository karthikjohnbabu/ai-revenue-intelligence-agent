import pandas as pd
from db import get_connection


def get_total_revenue():
    query = "SELECT SUM(revenue) AS total_revenue FROM fact_sales"
    with get_connection() as conn:
        df = pd.read_sql(query, conn)
    return df.to_dict(orient="records")[0]


def get_gross_margin():
    query = """
        SELECT 
            CAST(
                (SUM(revenue - cost) * 100.0 / NULLIF(SUM(revenue), 0))
            AS DECIMAL(5,2)) AS gross_margin_percent
        FROM fact_sales
    """
    with get_connection() as conn:
        df = pd.read_sql(query, conn)
    return df.to_dict(orient="records")[0]


def get_top_customers(limit=5):
    query = f"""
        SELECT TOP {limit}
            c.customer_name,
            SUM(f.revenue) AS total_revenue
        FROM fact_sales f
        JOIN dim_customer c 
            ON f.customer_key = c.customer_key
        GROUP BY c.customer_name
        ORDER BY total_revenue DESC
    """
    with get_connection() as conn:
        df = pd.read_sql(query, conn)
    return df.to_dict(orient="records")


def get_monthly_trend():
    query = """
        SELECT 
            d.year,
            d.month,
            d.month_name,
            SUM(f.revenue) AS monthly_revenue
        FROM fact_sales f
        JOIN dim_date d
            ON f.date_key = d.date_key
        GROUP BY d.year, d.month, d.month_name
        ORDER BY d.year, d.month
    """
    with get_connection() as conn:
        df = pd.read_sql(query, conn)
    return df.to_dict(orient="records")

def get_eda_summary():
    query = """
        SELECT 
            COUNT(*) AS total_records,
            SUM(revenue) AS total_revenue,
            AVG(revenue) AS avg_revenue,
            MIN(revenue) AS min_revenue,
            MAX(revenue) AS max_revenue
        FROM fact_sales
    """
    with get_connection() as conn:
        df = pd.read_sql(query, conn)

    return df.to_dict(orient="records")[0]