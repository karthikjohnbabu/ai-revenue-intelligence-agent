from sqlalchemy import text
from db import get_connection

conn = get_connection()

result = conn.execute(text("SELECT TOP 1 * FROM dim_customer"))

for row in result:
    print(row)

conn.close()