# app/formatter/response.py
"""
Converts raw database results into a clean,
structured response the frontend can display.
"""

from app.logger import get_logger

logger = get_logger(__name__)


def format_response(
    question   : str,
    sql        : str,
    db_result  : dict,
    is_valid   : bool,
    error_msg  : str = ""
) -> dict:
    """
    Builds the final API response object.
    """
    if not is_valid:
        return {
            "success" : False,
            "question": question,
            "sql"     : sql,
            "error"   : error_msg,
            "data"    : None,
            "summary" : f"Could not process your query: {error_msg}"
        }

    if not db_result["success"]:
        return {
            "success" : False,
            "question": question,
            "sql"     : sql,
            "error"   : db_result["error"],
            "data"    : None,
            "summary" : "Query execution failed."
        }

    rows     = db_result["rows"]
    columns  = db_result["columns"]
    summary  = build_summary(question, columns, rows)

    return {
        "success"  : True,
        "question" : question,
        "sql"      : sql,
        "error"    : None,
        "data"     : {
            "columns"  : columns,
            "rows"     : rows,
            "row_count": db_result["row_count"]
        },
        "summary"  : summary
    }


def build_summary(question: str, columns: list, rows: list) -> str:
    """
    Generates a short natural language summary of the results.
    Example: "Found 5 results for your query."
    """
    count = len(rows)
    if count == 0:
        return "No results found for your query."
    if count == 1:
        # For single row results, show the values inline
        values = ", ".join(str(v) for v in rows[0])
        return f"Result: {values}"
    return f"Found {count} result(s) for your query."