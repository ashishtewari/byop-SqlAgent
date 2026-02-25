"""SQL guardrails: restrict generated queries to read-only SELECT statements.

Used by the SQL tools before executing LLM-generated SQL to prevent
modification or destructive operations.
"""


def validate_sql(query: str) -> str:
    """Ensure the query is a safe, read-only SELECT statement.

    Rejects queries that do not start with SELECT or that contain
    forbidden keywords (delete, update, insert, drop, alter).

    Args:
        query: The SQL string to validate (e.g. from the SQL chain output).

    Returns:
        The same query string if valid.

    Raises:
        ValueError: If the query does not start with SELECT or contains
            a forbidden keyword.
    """
    query_lower = query.strip().lower()

    if not query_lower.startswith("select"):
        raise ValueError("Only SELECT queries allowed.")

    forbidden = ["delete", "update", "insert", "drop", "alter"]
    for word in forbidden:
        if word in query_lower:
            raise ValueError(f"Forbidden keyword detected: {word}")

    return query