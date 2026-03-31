# app/agent/sql_generator.py
"""
The SQL Generator is the heart of the entire project.

It takes:
  - The user's question (as a QueryIntent object)
  - Your database schema
  - Sample rows (so the LLM knows what data looks like)

And produces:
  - A valid SQL query string

The key technique here is 'Prompt Engineering' —
carefully crafting the instructions we give to Mistral
so it generates accurate, safe SQL every time.
"""

import re
from app.llm.mistral_client import call_llm
from app.db.schema_loader import get_schema_description, get_sample_rows
from app.agent.nlp_processor import QueryIntent
from app.logger import get_logger

logger = get_logger(__name__)

# ── System Prompt ─────────────────────────────────────────────────────────────
# This is the 'job description' we give to Mistral.
# It never changes — it tells the model WHO it is and HOW to behave.

SYSTEM_PROMPT = """You are an expert SQL generator for a SQLite database.
Your ONLY job is to convert natural language questions into valid SQLite SQL queries.

Rules you MUST follow:
1. Return ONLY the SQL query — no explanations, no markdown, no backticks.
2. Always use proper SQLite syntax.
3. Never use DROP, DELETE, UPDATE, INSERT, ALTER, or TRUNCATE.
4. Always use table aliases for readability (e.g. c for customers).
5. For date comparisons use: DATE('now', '-1 month'), DATE('now', '-1 year') etc.
6. If the question is unclear, generate the most reasonable SELECT query.
7. End every query with a semicolon.
8. Use LIMIT when asked for 'top N' or 'first N' results.
"""


def build_prompt(intent: QueryIntent, schema: str, samples: str) -> str:
    """
    Builds the complete prompt we send to Mistral.
    This includes the schema, sample data, and specific
    instructions tailored to the type of query detected.
    """

    # Add extra guidance based on what type of query this is
    type_hints = {
        "aggregate": "This query likely needs GROUP BY, COUNT, SUM or AVG.",
        "ranking"  : f"This query needs ORDER BY and LIMIT {intent.limit_number or 10}.",
        "filter"   : "This query needs a WHERE clause, possibly with date filtering.",
        "join"     : "This query likely needs JOIN across multiple tables.",
        "select"   : "This is a straightforward SELECT query.",
    }
    hint = type_hints.get(intent.query_type, "")

    prompt = f"""
DATABASE SCHEMA:
{schema}

SAMPLE DATA:
{samples}

QUERY TYPE HINT: {hint}

USER QUESTION: {intent.original_question}

Write the SQLite SQL query that answers this question.
Return ONLY the SQL query, nothing else.

SQL:"""

    return prompt.strip()


def extract_sql(raw_response: str) -> str:
    """
    Cleans the LLM's response to extract just the SQL.

    Even with strict instructions, LLMs sometimes add:
    - Markdown code blocks: ```sql ... ```
    - Explanations before/after the query
    - Extra whitespace

    This function strips all of that out.
    """
    # Remove markdown code blocks if present
    cleaned = re.sub(r'```sql\s*', '', raw_response, flags=re.IGNORECASE)
    cleaned = re.sub(r'```\s*',    '', cleaned)

    # If there's a SELECT statement, extract from there onwards
    select_match = re.search(r'\bSELECT\b', cleaned, re.IGNORECASE)
    if select_match:
        cleaned = cleaned[select_match.start():]

    # Take only the first query if multiple are returned
    # Split on semicolon and take the first non-empty part
    parts = cleaned.split(';')
    for part in parts:
        part = part.strip()
        if part.upper().startswith('SELECT'):
            return part + ';'

    return cleaned.strip()


def generate_sql(intent: QueryIntent) -> str:
    """
    Main function — orchestrates the full SQL generation process:
    1. Load schema
    2. Load sample rows for context
    3. Build the prompt
    4. Call the LLM
    5. Extract and return clean SQL
    """
    logger.info(f"Generating SQL for: {intent.original_question}")

    # Step 1: Load schema
    schema = get_schema_description()

    # Step 2: Load sample rows from the most relevant tables
    samples_list = []
    # Always include the main tables for context
    for table in ["customers", "orders", "products", "order_items"]:
        sample = get_sample_rows(table, limit=2)
        if sample:
            samples_list.append(f"-- {table}:\n{sample}")
    samples = "\n\n".join(samples_list)

    # Step 3: Build the prompt
    prompt = build_prompt(intent, schema, samples)
    logger.info(f"Prompt built | length={len(prompt)} chars")

    # Step 4: Call LLM
    raw_response = call_llm(prompt=prompt, system_prompt=SYSTEM_PROMPT)
    logger.info(f"Raw LLM response:\n{raw_response}")

    # Step 5: Extract clean SQL
    sql = extract_sql(raw_response)
    logger.info(f"Extracted SQL: {sql}")

    return sql