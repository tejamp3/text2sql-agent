# app/db/schema_loader.py
"""
This module reads your database schema and formats it
as a clean text description that we'll inject into
the LLM prompt later.

Why? Because the LLM needs to know your table names,
column names and types BEFORE it can generate correct SQL.
"""

from sqlalchemy import inspect, text
from app.db.connection import engine
from app.logger import get_logger

logger = get_logger(__name__)

def get_schema_description() -> str:
    """
    Returns a human-readable + LLM-friendly description
    of the entire database schema.
    Example output:
      Table: customers
        - customer_id (INTEGER) PRIMARY KEY
        - name (VARCHAR)
        ...
    """
    inspector = inspect(engine)
    tables    = inspector.get_table_names()
    schema_parts = []

    for table_name in tables:
        columns = inspector.get_columns(table_name)
        pk_cols = inspector.get_pk_constraint(table_name).get("constrained_columns", [])
        fk_list = inspector.get_foreign_keys(table_name)

        fk_map = {}
        for fk in fk_list:
            for col in fk["constrained_columns"]:
                fk_map[col] = f"{fk['referred_table']}.{fk['referred_columns'][0]}"

        lines = [f"Table: {table_name}"]
        for col in columns:
            col_name  = col["name"]
            col_type  = str(col["type"])
            flags     = []
            if col_name in pk_cols:
                flags.append("PRIMARY KEY")
            if col_name in fk_map:
                flags.append(f"FOREIGN KEY → {fk_map[col_name]}")
            flag_str = f"  [{', '.join(flags)}]" if flags else ""
            lines.append(f"  - {col_name} ({col_type}){flag_str}")

        schema_parts.append("\n".join(lines))

    full_schema = "\n\n".join(schema_parts)
    logger.info(f"Schema loaded: {len(tables)} tables found.")
    return full_schema


def get_sample_rows(table_name: str, limit: int = 3) -> str:
    """
    Returns a few sample rows from a table.
    This helps the LLM understand what the data looks like,
    improving SQL generation accuracy significantly.
    """
    try:
        with engine.connect() as conn:
            result = conn.execute(text(f"SELECT * FROM {table_name} LIMIT {limit}"))
            rows   = result.fetchall()
            cols   = list(result.keys())
            if not rows:
                return f"(no data in {table_name})"
            lines  = [", ".join(cols)]
            for row in rows:
                lines.append(", ".join(str(v) for v in row))
            return "\n".join(lines)
    except Exception as e:
        logger.error(f"Could not fetch sample rows from {table_name}: {e}")
        return ""