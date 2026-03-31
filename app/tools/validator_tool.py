# app/tools/validator_tool.py
"""
The Safety & Validation layer.
Three levels of protection:
  Level 1 - Keyword blacklist  (block dangerous SQL commands)
  Level 2 - Syntax check       (catch malformed SQL before execution)
  Level 3 - LLM self-critique  (semantic correctness check)
"""

import re
import sqlglot
from dataclasses import dataclass
from app.llm.mistral_client import call_llm
from app.logger import get_logger

logger = get_logger(__name__)

# ── Dangerous keywords we NEVER allow ────────────────────────────────────────
BLACKLISTED_KEYWORDS = [
    "DROP", "DELETE", "UPDATE", "INSERT", "ALTER",
    "TRUNCATE", "REPLACE", "CREATE", "GRANT", "REVOKE",
    "ATTACH", "DETACH", "PRAGMA", "EXEC", "EXECUTE"
]


@dataclass
class ValidationResult:
    is_valid      : bool
    error_message : str  = ""
    fixed_sql     : str  = ""


def check_blacklist(sql: str) -> ValidationResult:
    """
    Level 1: Block any SQL containing dangerous keywords.
    Simple but the most important check.
    """
    sql_upper = sql.upper()
    for keyword in BLACKLISTED_KEYWORDS:
        # Use word boundary to avoid false positives
        # e.g. 'DELETED_AT' column should not be blocked
        pattern = rf'\b{keyword}\b'
        if re.search(pattern, sql_upper):
            logger.warning(f"Blacklisted keyword detected: {keyword}")
            return ValidationResult(
                is_valid=False,
                error_message=f"Unsafe SQL detected: '{keyword}' is not allowed."
            )
    return ValidationResult(is_valid=True)


def check_syntax(sql: str) -> ValidationResult:
    """
    Level 2: Parse the SQL using sqlglot to check for syntax errors.
    sqlglot is a SQL parser — it reads SQL like a compiler would
    and tells us if it's valid before we even run it.
    """
    try:
        errors = sqlglot.parse(sql, error_level=sqlglot.ErrorLevel.RAISE)
        return ValidationResult(is_valid=True)
    except sqlglot.errors.ParseError as e:
        logger.warning(f"SQL syntax error: {e}")
        return ValidationResult(
            is_valid=False,
            error_message=f"SQL syntax error: {str(e)}"
        )


def check_select_only(sql: str) -> ValidationResult:
    """
    Level 3: Ensure the query starts with SELECT.
    Even after blacklist check, we enforce SELECT-only queries.
    """
    cleaned = sql.strip().upper()
    if not cleaned.startswith("SELECT"):
        logger.warning("Query does not start with SELECT")
        return ValidationResult(
            is_valid=False,
            error_message="Only SELECT queries are allowed."
        )
    return ValidationResult(is_valid=True)


def llm_self_critique(sql: str, question: str, schema: str) -> ValidationResult:
    """
    Level 4: Ask the LLM itself to verify the SQL is correct.
    This catches semantic errors — cases where the SQL is valid
    but doesn't actually answer the question correctly.
    Example: User asked for 'top 5' but query has no LIMIT clause.
    """
    prompt = f"""
You are a SQL reviewer. Check if this SQL query correctly answers the question.

Question: {question}
SQL: {sql}
Schema summary: {schema[:500]}

Reply in this exact format:
VALID: <yes or no>
ISSUE: <describe the issue if any, or 'none'>
FIX: <corrected SQL if needed, or 'none'>
"""
    try:
        response = call_llm(prompt=prompt, system_prompt="You are an expert SQL reviewer.")
        lines    = response.strip().split('\n')
        result   = {}
        for line in lines:
            if ':' in line:
                key, val = line.split(':', 1)
                result[key.strip().upper()] = val.strip()

        is_valid = result.get("VALID", "no").lower() == "yes"
        issue    = result.get("ISSUE", "")
        fix      = result.get("FIX",   "")

        if is_valid:
            return ValidationResult(is_valid=True)
        else:
            return ValidationResult(
                is_valid=False,
                error_message=issue,
                fixed_sql=fix if fix.upper().startswith("SELECT") else ""
            )
    except Exception as e:
        logger.error(f"LLM self-critique failed: {e}")
        # If critique itself fails, don't block the query
        return ValidationResult(is_valid=True)


def validate_sql(sql: str, question: str = "", schema: str = "") -> ValidationResult:
    """
    Master validation function — runs all checks in order.
    Stops at the first failure.
    """
    logger.info(f"Validating SQL: {sql[:100]}...")

    # Level 1: Blacklist
    result = check_blacklist(sql)
    if not result.is_valid:
        return result

    # Level 2: SELECT only
    result = check_select_only(sql)
    if not result.is_valid:
        return result

    # Level 3: Syntax
    result = check_syntax(sql)
    if not result.is_valid:
        return result

    # Level 4: LLM self-critique (only if question provided)
    if question and schema:
        result = llm_self_critique(sql, question, schema)
        if not result.is_valid:
            logger.info(f"LLM critique found issue: {result.error_message}")
            return result

    logger.info("SQL passed all validation checks.")
    return ValidationResult(is_valid=True)