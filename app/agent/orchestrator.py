# app/agent/orchestrator.py
"""
The Orchestrator ties every component together.
This is the single function the API calls —
it runs the full pipeline from question to answer.

Flow:
  Question → NLP → SQL Generation → Validation → Retry? → Execute → Format
"""

from app.agent.nlp_processor import process_query
from app.agent.sql_generator import generate_sql
from app.tools.validator_tool import validate_sql
from app.tools.executor_tool import execute_sql
from app.formatter.response import format_response
from app.db.schema_loader import get_schema_description
from app.config import settings
from app.logger import get_logger

logger = get_logger(__name__)


def run_pipeline(question: str) -> dict:
    """
    Runs the full Text-to-SQL pipeline.
    Includes a retry loop — if validation fails,
    it tries to regenerate SQL up to MAX_RETRIES times.
    """
    logger.info(f"Pipeline started | question: {question}")
    schema = get_schema_description()

    # Step 1: Understand the question
    intent = process_query(question)

    sql         = ""
    last_error  = ""

    # Step 2: Generate + Validate with retry loop
    for attempt in range(1, settings.MAX_RETRIES + 1):
        logger.info(f"Attempt {attempt} of {settings.MAX_RETRIES}")

        # Generate SQL
        sql = generate_sql(intent)

        # Validate SQL
        validation = validate_sql(
            sql      = sql,
            question = question,
            schema   = schema
        )

        if validation.is_valid:
            logger.info("Validation passed.")
            break

        # If LLM provided a fix, use it directly
        if validation.fixed_sql:
            logger.info("Using LLM-provided fix.")
            sql        = validation.fixed_sql
            break

        last_error = validation.error_message
        logger.warning(f"Validation failed: {last_error}. Retrying...")

    else:
        # All retries exhausted
        logger.error("All retries exhausted.")
        return format_response(
            question  = question,
            sql       = sql,
            db_result = {"success": False, "error": last_error,
                         "columns": [], "rows": [], "row_count": 0},
            is_valid  = False,
            error_msg = f"Could not generate a valid query after {settings.MAX_RETRIES} attempts."
        )

    # Step 3: Execute
    db_result = execute_sql(sql)

    # Step 4: Format and return
    return format_response(
        question  = question,
        sql       = sql,
        db_result = db_result,
        is_valid  = True
    )