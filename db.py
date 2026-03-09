import os
from sqlalchemy import create_engine
from dotenv import load_dotenv
import urllib

load_dotenv()

server = os.getenv("DB_SERVER", "127.0.0.1")
port = os.getenv("DB_PORT", "1433")
database = os.getenv("DB_DATABASE", "AI_Sales_Demo")
username = os.getenv("DB_USERNAME", "sa")
password = os.getenv("DB_PASSWORD", "Admin@123")

connection_string = (
    f"DRIVER={{ODBC Driver 18 for SQL Server}};"
    f"SERVER={server},{port};"
    f"DATABASE={database};"
    f"UID={username};"
    f"PWD={password};"
    "Encrypt=no;"
    "TrustServerCertificate=yes;"
)

params = urllib.parse.quote_plus(connection_string)

engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")

def get_connection():
    return engine.connect()