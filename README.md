# AI Revenue Intelligence Agent

An **AI-powered analytics agent** that allows users to ask business questions in natural language and retrieve insights from a revenue analytics database.

The system automatically:
- understands user questions
- generates SQL queries
- retrieves data from a star schema database
- explains insights in business language

The application combines **LLM reasoning, tool-based agents, and a modern data architecture** to provide an AI-powered BI experience.

---

## Key Features

### Natural Language Data Queries

Ask questions like:

```
What is the total revenue?
Show weekly revenue trend for 2026
Top 5 customers by revenue
Revenue by product category
```

### AI Agent Reasoning

The agent analyzes the question and decides whether to:
- call a KPI tool
- generate SQL dynamically

### Automatic SQL Generation

When KPI tools are insufficient, the AI generates safe SQL queries to retrieve data.

### Star Schema Analytics

The system queries a dimensional data model optimized for business intelligence.

### Interactive Chat Interface

Users interact with the agent through a conversational UI built with **Streamlit**.

---

## System Architecture

The system is built as a multi-layer architecture.

```
User
│
▼
Streamlit Chat UI
│
▼
FastAPI Backend
│
▼
AI Agent (LLM Reasoning + Tool Selection)
│
▼
Tool Layer
├── KPI Analytics Tools
└── SQL Query Tool
│
▼
SQL Server Database
│
▼
Star Schema Data Warehouse
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Backend API | FastAPI |
| AI Agent | OpenAI LLM with tool-calling |
| Database | Microsoft SQL Server |
| Data Model | Star Schema (Fact + Dimensions) |
| Language | Python |

**Libraries:**

```
fastapi
uvicorn
streamlit
pandas
sqlalchemy
pyodbc
openai
python-dotenv
requests
```

---

## Database Schema

The system uses a **star schema** commonly used in analytics platforms.

### Fact Table — `fact_sales`

Contains transactional metrics:

| Column | Description |
|---|---|
| date_key | Foreign key to dim_date |
| customer_key | Foreign key to dim_customer |
| product_key | Foreign key to dim_product |
| region_key | Foreign key to dim_region |
| quantity | Units sold |
| revenue | Total revenue |
| cost | Cost of goods |
| tax_amount | Tax applied |
| discount_amount | Discount applied |

### Dimension Tables

**dim_customer**
- customer_key, customer_name, customer_segment, country

**dim_product**
- product_key, product_name, category, brand

**dim_region**
- region_key, region_name, country

**dim_date**
- date_key, full_date, day, month, quarter, year

---

## How the AI Agent Works

The agent follows a **reasoning loop**:

```
User Question
↓
LLM interprets intent
↓
Agent selects tool
↓
Execute KPI tool OR SQL query
↓
Retrieve data
↓
LLM explains results
```

### Example

**User:**
```
Show weekly revenue trend
```

**Agent reasoning:**
```
No KPI tool exists
↓
Generate SQL query
↓
Execute SQL
↓
Return results
↓
Explain insight
```

---

## Running the Project

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Start backend API

```bash
uvicorn main:app --reload
```

### 3. Start Streamlit UI

```bash
streamlit run app.py
```

### 4. Open browser

```
http://localhost:8501
```

---

## Example Questions to Try

```
What is the total revenue?
Show monthly revenue trend
Top 5 customers by revenue
Revenue by region
Which product category has the highest revenue?
Explain the database schema
```

---

## Safety Guardrails

The SQL tool only allows **read-only queries**.

Blocked operations:

```
DROP, DELETE, UPDATE, INSERT, ALTER, TRUNCATE
```

This ensures the agent cannot modify or damage the database.

---

## Project Structure

```
ai-revenue-intelligence-agent/
├── app.py              # Streamlit chat UI
├── main.py             # FastAPI backend
├── ai_agent.py         # LLM agent logic
├── db.py               # Database connection
├── kpi_service.py      # KPI query tools
├── memory_store.py     # Conversation memory
├── test_db.py          # Database connection test
└── requirements.txt    # Python dependencies
```

---

## Use Cases

- Business analytics
- Revenue analysis
- Natural language querying of data warehouses
- AI-powered BI tools
- LLM agent experimentation

---

## Future Improvements

- Schema auto-discovery from database
- Self-correcting SQL generation
- Automatic chart generation
- Advanced data insights
- Role-based data access

---

## Author

**Karthik John Babu**

---

## License

MIT License
