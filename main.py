from fastapi import FastAPI
from kpi_service import (
    get_total_revenue,
    get_gross_margin,
    get_top_customers,
    get_monthly_trend
)
from ai_agent import ask_agent

app = FastAPI(title="AI Sales KPI Agent")

@app.post("/ask")
def ask(session_id: str, question: str):
    return ask_agent(session_id, question)


@app.get("/")
def root():
    return {"message": "AI Sales Agent is running"}


@app.get("/kpi/total-revenue")
def total_revenue():
    return get_total_revenue()


@app.get("/kpi/gross-margin")
def gross_margin():
    return get_gross_margin()


@app.get("/kpi/top-customers")
def top_customers(limit: int = 5):
    return get_top_customers(limit)


@app.get("/kpi/monthly-trend")
def monthly_trend():
    return get_monthly_trend()