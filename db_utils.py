import sqlite3
import os
import json

DB_PATH = os.getenv("QA_DB_PATH", "output/qa_metadata.db")

def get_connection():
    # Ensure the output folder exists
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS call_metadata (
            call_id TEXT PRIMARY KEY,
            user_name TEXT,
            agent_name TEXT,
            customer_name TEXT,
            call_date TEXT,
            customer_phone TEXT,
            metadata_json TEXT
        )
    """)
    return conn

def insert_metadata(call_id, metadata):
    conn = get_connection()
    conn.execute(
        "INSERT OR REPLACE INTO call_metadata (call_id, user_name, agent_name, customer_name, call_date, customer_phone, metadata_json) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            call_id,
            metadata.get("user_name"),
            metadata.get("agent_name"),
            metadata.get("customer_name"),
            metadata.get("call_date"),
            metadata.get("customer_phone"),
            json.dumps(metadata),
        ),
    )
    conn.commit()
    conn.close()

def get_metadata(call_id):
    conn = get_connection()
    cur = conn.execute("SELECT metadata_json FROM call_metadata WHERE call_id = ?", (call_id,))
    row = cur.fetchone()
    conn.close()
    if row:
        return json.loads(row[0])
    return {}
