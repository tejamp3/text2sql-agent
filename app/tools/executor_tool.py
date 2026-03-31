# app/tools/executor_tool.py
"""
Executes validated SQL against the database
and returns structured results.
"""

from sqlalchemy import text
from app.db.connection import engine
from app.config import settings
from app.logger import get_logger

logger = get_logger(__name__)


def execute_sql(sql: str) -> dict:
    """
    Runs the SQL query and returns results as a dictionary.
    Returns:
      success  : True/False
      columns  : list of column names
      rows     : list of row tuples
      row_count: number of rows returned
      error    : error message if failed
    """
    logger.info(f"Executing SQL: {sql[:100]}...")
    try:
        with engine.connect() as conn:
            result   = conn.execute(text(sql))
            columns  = list(result.keys())
            rows     = result.fetchmany(settings.MAX_ROWS_RETURNED)
            rows     = [list(row) for row in rows]

            logger.info(f"Query returned {len(rows)} rows.")
            return {
                "success"  : True,
                "columns"  : columns,
                "rows"     : rows,
                "row_count": len(rows),
                "error"    : None
            }
    except Exception as e:
        logger.error(f"SQL execution failed: {e}")
        return {
            "success"  : False,
            "columns"  : [],
            "rows"     : [],
            "row_count": 0,
            "error"    : str(e)
        }