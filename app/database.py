"""Database connections for the SQL agent.

Wraps the configured SQLite (or other) URIs as LangChain SQLDatabase instances
used by the tools and SQL chains to run generated queries.
"""

from langchain_community.utilities import SQLDatabase
from config import SALES_DB_URI, HR_DB_URI, FINANCE_DB_URI

sales_db = SQLDatabase.from_uri(SALES_DB_URI)
hr_db = SQLDatabase.from_uri(HR_DB_URI)
finance_db = SQLDatabase.from_uri(FINANCE_DB_URI)