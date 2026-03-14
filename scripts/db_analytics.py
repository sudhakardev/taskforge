from common.database import engine
from sqlalchemy import text
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

def run_analytics():
    queries = {
        "Job Status Distribution": "SELECT status, count(*) AS total_count FROM jobs GROUP BY status;",
        "Average Completion Time by Type (Seconds)": """
            SELECT type, 
                   ROUND(AVG(EXTRACT(EPOCH FROM (completed_at - created_at)))::numeric, 2) AS avg_sec 
            FROM jobs 
            WHERE status = 'completed' 
            GROUP BY type 
            ORDER BY avg_sec DESC;
        """,
        "High Priority Jobs (Priority = 1)": "SELECT id, type, status, created_at FROM jobs WHERE priority = 1;"
    }

    with engine.connect() as connection:
        for title, query in queries.items():
            print(f"\n--- {title} ---")
            result = connection.execute(text(query))
            rows = result.fetchall()
            if not rows:
                print("No records found.")
            else:
                # Simple table headers
                print(" | ".join(result.keys()))
                print("-" * 50)
                for row in rows:
                    print(" | ".join(str(val) for val in row))

if __name__ == "__main__":
    run_analytics()
