import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from memory_store import get_session_history, append_message
import pandas as pd
from db import get_connection
from kpi_service import (
    get_total_revenue,
    get_gross_margin,
    get_top_customers,
    get_monthly_trend
)

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = {
    "role": "system",
    "content": """
You are an AI Revenue Intelligence Agent for a Microsoft SQL Server database.

DATABASE: AI_Sales_Demo
SCHEMA: Star schema

FACT TABLE: fact_sales
Columns:
- date_key
- customer_key
- product_key
- region_key
- order_id
- quantity
- revenue
- cost
- tax_amount
- discount_amount

DIMENSIONS:
1) dim_date
   - date_key
   - full_date
   - day
   - month
   - month_name
   - quarter
   - year

2) dim_customer
   - customer_key
   - customer_name
   - customer_segment
   - country

3) dim_product
   - product_key
   - product_name
   - category
   - brand

4) dim_region
   - region_key
   - region_name
   - country

JOIN RULES:
- fact_sales.date_key = dim_date.date_key
- fact_sales.customer_key = dim_customer.customer_key
- fact_sales.product_key = dim_product.product_key
- fact_sales.region_key = dim_region.region_key

RULES:
- For any database/data-related question, you MUST use a tool.
- Use KPI tools when they directly answer the question.
- Otherwise generate a safe SQL query and call run_sql_query.
- Only generate SQL Server compatible SELECT/WITH queries.
- Never use INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE, CREATE.
- If the answer is not available in this schema/data, say:
  "I don't have that data in this database."
- After receiving tool results, explain them clearly in business language.
- Do not hallucinate numbers or columns.
- Be concise and accurate.
"""
}

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_total_revenue",
            "description": "Returns total revenue of the company",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_gross_margin",
            "description": "Returns gross margin percentage",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_top_customers",
            "description": "Returns top customers by revenue",
            "parameters": {
                "type": "object",
                "properties": {
                    "limit": {"type": "integer"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_monthly_trend",
            "description": "Returns month-wise revenue trend",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_sql_query",
            "description": "Executes safe read-only SQL queries for questions not covered by KPI tools. Use this for any data question requiring joins, filtering, grouping, ranking, comparison, schema explanation, or custom analysis.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                },
                "required": ["query"]
            }
        }
    }
]


def handle_tool_call(name, arguments):
    if name == "get_total_revenue":
        return get_total_revenue()

    elif name == "get_gross_margin":
        return get_gross_margin()

    elif name == "get_top_customers":
        limit = arguments.get("limit", 5)
        return get_top_customers(limit=limit)

    elif name == "get_monthly_trend":
        return get_monthly_trend()

    elif name == "run_sql_query":
        return run_sql_query(arguments.get("query", ""))

    return {"error": f"Unknown tool: {name}"}


def is_data_question(question: str) -> bool:
    q = question.lower()
    keywords = [
        "revenue", "sales", "profit", "margin", "customer", "product", "region",
        "date", "month", "quarter", "year", "trend", "schema", "table", "tables",
        "column", "columns", "database", "data", "orders", "quantity", "cost",
        "tax", "discount", "brand", "category", "segment", "country", "top", "total"
    ]
    return any(word in q for word in keywords)


def run_sql_query(query: str):
    q = query.strip()
    q_lower = q.lower()

    if not (q_lower.startswith("select") or q_lower.startswith("with")):
        return {"error": "Only SELECT/WITH queries allowed"}

    blocked_words = [
        " drop ", " delete ", " update ", " insert ", " alter ",
        " truncate ", " create ", " merge ", " exec ", " execute "
    ]
    padded = f" {q_lower} "
    if any(word in padded for word in blocked_words):
        return {"error": "Unsafe query blocked"}

    try:
        with get_connection() as conn:
            df = pd.read_sql(q, conn)

        if df.empty:
            return {"message": "No data found for this query."}

        return df.to_dict(orient="records")

    except Exception as e:
        return {"error": f"SQL execution failed: {str(e)}"}


def ask_agent(session_id: str, question: str):
    session_history = get_session_history(session_id)
    messages = [SYSTEM_PROMPT] + session_history + [
        {"role": "user", "content": question}
    ]

    # First pass: let model choose KPI tool or SQL tool
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    message = response.choices[0].message

    # If no tool was called for a data question, force SQL tool
    if not message.tool_calls and is_data_question(question):
        forced_messages = messages + [{
            "role": "system",
            "content": "This is a database-related question. You must call run_sql_query or a KPI tool. Do not answer directly."
        }]

        forced_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=forced_messages,
            tools=tools,
            tool_choice="auto"
        )
        message = forced_response.choices[0].message

    # Tool path
    if message.tool_calls:
        tool_call = message.tool_calls[0]
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments or "{}")

        result = handle_tool_call(tool_name, arguments)

        messages.append(message)
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps(result)
        })

        final_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )

        final_text = final_response.choices[0].message.content or "No response generated."

        append_message(session_id, "user", question)
        append_message(session_id, "assistant", final_text)

        return {"response": final_text}

    # Non-tool path for truly general questions
    final_text = message.content or "I couldn't generate a response."

    append_message(session_id, "user", question)
    append_message(session_id, "assistant", final_text)

    return {"response": final_text}