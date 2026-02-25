"""Agent tools for SQL queries and chart generation.

This module defines LangChain tools used by the SQL agent:
- SalesDB, HRDB, FinanceDB: natural-language to SQL over sales.db, hr.db, finance.db.
- ChartGenerator: build a bar chart from JSON data and save as PNG.

Also provides helpers to clean LLM-generated SQL (strip markdown fences, SQLQuery prefix).
"""

import io
import re
import base64
import json
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
from langchain_classic.tools import Tool
from langchain_classic.chains import create_sql_query_chain
from langchain_openai import ChatOpenAI
from database import sales_db, hr_db, finance_db
from guardrails import validate_sql

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

sales_sql_chain = create_sql_query_chain(llm, sales_db)
hr_sql_chain = create_sql_query_chain(llm, hr_db)
finance_sql_chain = create_sql_query_chain(llm, finance_db)


def _strip_sql_query_prefix(raw: str) -> str:
    """Remove a leading 'SQLQuery:' prefix from LLM output.

    Some prompts cause the model to return "SQLQuery: SELECT ..." which would
    cause a syntax error if executed. This strips that prefix.

    Args:
        raw: Raw string that may start with "SQLQuery:" (case-insensitive).

    Returns:
        The string with the prefix removed and surrounding whitespace stripped.
    """
    s = raw.strip()
    for prefix in ("SQLQuery:", "sqlquery:"):
        if s.lower().startswith(prefix):
            s = s[len(prefix):].strip()
            break
    return s


def _strip_markdown_code_block(raw: str) -> str:
    """Remove markdown code fences (e.g. ```sql ... ```) from LLM output.

    If the model wraps the SQL in a fenced block, extract only the inner content
    so it can be executed without syntax errors.

    Args:
        raw: String that may be wrapped in ```[lang] ... ```. Can be non-string;
            will be converted to string.

    Returns:
        The inner content of the first code block, or the original string
        if no matching fence is found.
    """
    if not isinstance(raw, str):
        return str(raw)
    s = raw.strip()
    # Find first ``` (optional lang) and content up to closing ```
    match = re.search(r"```(?:\w*)\s*\n?(.*?)```", s, re.DOTALL | re.IGNORECASE)
    if match:
        s = match.group(1).strip()
    else:
        # Fallback: content between first fence (after newline if any) and last ```
        if "```" in s:
            first = s.find("```")
            after_first = s.find("\n", first)
            start = (after_first + 1) if after_first != -1 else (first + 3)
            end = s.rfind("```")
            if end > start:
                s = s[start:end].strip()
    return s


def _clean_generated_sql(raw: str) -> str:
    """Normalize LLM-generated SQL into executable form.

    Applies, in order: markdown fence stripping, SQLQuery prefix removal,
    and removal of any remaining backtick fragments.

    Args:
        raw: Raw output from the SQL chain (string or dict with 'sql'/'query'/'result').

    Returns:
        A trimmed string containing only the SQL statement.
    """
    if isinstance(raw, dict):
        raw = raw.get("sql") or raw.get("query") or raw.get("result") or str(raw)
    s = _strip_markdown_code_block(str(raw))
    s = _strip_sql_query_prefix(s)
    # Last resort: remove any remaining fence fragments
    for fragment in ("```sql", "```SQL", "```"):
        if s.startswith(fragment):
            s = s[len(fragment):].lstrip("\n\r")
        if s.rstrip().endswith("```"):
            s = s[: s.rfind("```")].rstrip()
    return s.strip()


def _run_sql_chain(sql_chain, db, question: str) -> str:
    """Run the SQL chain for a natural-language question and execute the result on the given DB.

    Args:
        sql_chain: A runnable that accepts {"question": str} and returns SQL text.
        db: A LangChain SQLDatabase instance to run the SQL against.
        question: Natural-language question (e.g. "How many customers?").

    Returns:
        The result of executing the generated SQL on the database (e.g. table text or scalar).
    """
    raw = sql_chain.invoke({"question": question})
    sql = _clean_generated_sql(raw)
    # validate_sql(sql)
    return db.run(sql)


def sales_tool(query: str) -> str:
    """Answer a natural-language question using the sales database.

    Uses the sales SQL chain to generate SELECT SQL, then runs it on sales.db.
    Use for questions about customers, orders, products, and order items.

    Args:
        query: Natural-language question (e.g. "Total revenue by month").

    Returns:
        Query result as a string (e.g. formatted table or count).
    """
    return _run_sql_chain(sales_sql_chain, sales_db, query)


def hr_tool(query: str) -> str:
    """Answer a natural-language question using the HR database.

    Uses the HR SQL chain to generate SELECT SQL, then runs it on hr.db.
    Use for questions about employees, departments, leave records, etc.

    Args:
        query: Natural-language question (e.g. "How many employees in Engineering?").

    Returns:
        Query result as a string (e.g. formatted table or count).
    """
    return _run_sql_chain(hr_sql_chain, hr_db, query)


def finance_tool(query: str) -> str:
    """Answer a natural-language question using the finance database.

    Uses the finance SQL chain to generate SELECT SQL, then runs it on finance.db.
    Use for questions about expenses, refunds, categories, and totals.

    Args:
        query: Natural-language question (e.g. "Total expenses last year").

    Returns:
        Query result as a string (e.g. formatted table or count).
    """
    return _run_sql_chain(finance_sql_chain, finance_db, query)


def chart_tool(data) -> str:
    """Generate a bar chart from JSON data and save it as a PNG file.

    Accepts either:
    - Chart.js-style object: {"data": {"labels": [...], "datasets": [{"label", "data": [...]}]}, "type": "bar"}
    - Table format: list of dicts or a JSON string that pandas can read (e.g. array of rows).

    The chart is saved to chart_output.png in the project root. The function returns
    a message with the file path so the user can open the image.

    Args:
        data: Chart data as a JSON string or a dict (e.g. from the agent's tool input).
            For Chart.js format, "data.labels" and "data.datasets[0].data" are used.

    Returns:
        A short message indicating the chart was saved and the absolute path to the PNG file.
    """
    if isinstance(data, dict):
        parsed = data
    else:
        data_str = str(data).strip()
        try:
            parsed = json.loads(data_str)
        except json.JSONDecodeError:
            parsed = json.loads(data_str.strip("`").strip())
    # Chart.js-style: { "data": { "labels": [...], "datasets": [{ "label", "data": [...] }] }, "type": "bar" }
    if isinstance(parsed, dict) and "data" in parsed and isinstance(parsed["data"], dict):
        d = parsed["data"]
        labels = d.get("labels") or []
        datasets = d.get("datasets") or []
        if labels and datasets and isinstance(datasets[0].get("data"), list):
            values = datasets[0]["data"]
            df = pd.DataFrame({"label": labels, "value": values}).set_index("label")
        else:
            df = pd.DataFrame(parsed)
    else:
        # Table format: list of records or JSON string (use StringIO so pandas doesn't treat as path)
        if isinstance(parsed, list):
            df = pd.DataFrame(parsed)
        else:
            raw = data if isinstance(data, str) else json.dumps(parsed)
            df = pd.read_json(io.StringIO(raw))
    fig, ax = plt.subplots()
    df.plot(ax=ax, kind="bar", legend=False)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png")
    plt.close(fig)
    buffer.seek(0)
    png_bytes = buffer.read()
    # Save to file so user can open the chart
    project_root = Path(__file__).resolve().parent.parent
    chart_path = project_root / "chart_output.png"
    chart_path.write_bytes(png_bytes)
    return f"Chart saved to: {chart_path}\nOpen that file to view the chart."

tools = [
    Tool(name="SalesDB", func=sales_tool, description="Sales related queries"),
    Tool(name="HRDB", func=hr_tool, description="HR related queries"),
    Tool(name="FinanceDB", func=finance_tool, description="Finance related queries"),
    Tool(name="ChartGenerator", func=chart_tool, description="Generate chart from JSON table data")
]