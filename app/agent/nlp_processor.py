# app/agent/nlp_processor.py
"""
The NLP Processor analyses the user's question and extracts
structured information from it BEFORE we try to generate SQL.

Why do this step at all?
Without it, we send raw ambiguous text to the LLM.
With it, we send a richer, cleaner context — accuracy improves.

Think of this as a 'pre-flight check' before SQL generation.
"""

import re
from dataclasses import dataclass
from typing import Optional
from app.logger import get_logger

logger = get_logger(__name__)


@dataclass
class QueryIntent:
    """
    A structured container for everything we know
    about what the user is asking.
    A 'dataclass' is just a clean way to group related data.
    """
    original_question : str
    cleaned_question  : str
    query_type        : str   # select, aggregate, filter, join, ranking
    has_time_filter   : bool
    has_aggregation   : bool
    has_limit         : bool
    limit_number      : Optional[int]
    tables_mentioned  : list
    keywords          : list


# Words that hint at aggregation (COUNT, SUM, AVG...)
AGGREGATION_KEYWORDS = [
    "total", "sum", "average", "avg", "count", "how many",
    "maximum", "minimum", "max", "min", "revenue", "sales"
]

# Words that hint at time-based filtering
TIME_KEYWORDS = [
    "today", "yesterday", "last week", "last month", "last year",
    "this month", "this year", "recent", "latest", "past"
]

# Words that hint at LIMIT / TOP N
LIMIT_KEYWORDS = ["top", "first", "last", "limit", "best", "worst"]

# Map natural language table hints to actual table names
TABLE_HINTS = {
    "customer"  : "customers",
    "customers" : "customers",
    "order"     : "orders",
    "orders"    : "orders",
    "product"   : "products",
    "products"  : "products",
    "payment"   : "payments",
    "payments"  : "payments",
    "category"  : "categories",
    "categories": "categories",
    "item"      : "order_items",
    "items"     : "order_items",
}


def process_query(question: str) -> QueryIntent:
    """
    Takes a raw natural language question and returns
    a QueryIntent object with structured information.
    """
    logger.info(f"Processing query: {question}")

    # Clean the question — lowercase, strip extra spaces
    cleaned = question.strip().lower()
    cleaned = re.sub(r'\s+', ' ', cleaned)

    # Detect aggregation
    has_agg = any(kw in cleaned for kw in AGGREGATION_KEYWORDS)

    # Detect time filter
    has_time = any(kw in cleaned for kw in TIME_KEYWORDS)

    # Detect LIMIT / TOP N
    has_limit    = any(kw in cleaned for kw in LIMIT_KEYWORDS)
    limit_number = None

    # Try to extract the actual number — "top 5", "first 10", "limit 3"
    limit_match = re.search(
        r'\b(top|first|last|limit)\s+(\d+)\b', cleaned
    )
    if limit_match:
        limit_number = int(limit_match.group(2))

    # Detect which tables are likely involved
    tables_mentioned = []
    for hint, table in TABLE_HINTS.items():
        if hint in cleaned and table not in tables_mentioned:
            tables_mentioned.append(table)

    # Determine query type
    if has_agg:
        query_type = "aggregate"
    elif has_limit:
        query_type = "ranking"
    elif has_time:
        query_type = "filter"
    elif len(tables_mentioned) > 1:
        query_type = "join"
    else:
        query_type = "select"

    # Extract meaningful keywords (remove stop words)
    stop_words = {
        "show", "me", "get", "find", "list", "what", "which",
        "the", "a", "an", "of", "in", "for", "and", "or",
        "all", "is", "are", "was", "were", "by", "with"
    }
    words    = re.findall(r'\b[a-z]+\b', cleaned)
    keywords = [w for w in words if w not in stop_words]

    intent = QueryIntent(
        original_question = question,
        cleaned_question  = cleaned,
        query_type        = query_type,
        has_time_filter   = has_time,
        has_aggregation   = has_agg,
        has_limit         = has_limit,
        limit_number      = limit_number,
        tables_mentioned  = tables_mentioned,
        keywords          = keywords
    )

    logger.info(
        f"Intent detected | type={query_type} | "
        f"agg={has_agg} | time={has_time} | "
        f"limit={limit_number} | tables={tables_mentioned}"
    )
    return intent