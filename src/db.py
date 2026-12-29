"""DuckDB synthetic database setup and read-only SQL guardrail."""

import re
import duckdb
import pandas as pd

FORBIDDEN_KEYWORDS = (
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "REPLACE",
    "TRUNCATE",
    "ATTACH",
    "DETACH",
    "COPY",
    "EXPORT",
    "IMPORT",
    "PRAGMA",
    "CALL",
)


def get_connection() -> duckdb.DuckDBPyConnection:
    """Create an in-memory DuckDB connection seeded with synthetic SaaS data."""
    conn = duckdb.connect(database=":memory:")
    _seed_data(conn)
    return conn


def _seed_data(conn: duckdb.DuckDBPyConnection) -> None:
    """Populate customers, subscriptions, and orders tables."""
    conn.execute(
        """
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            company_name VARCHAR,
            region VARCHAR,
            industry VARCHAR,
            created_at DATE
        );

        INSERT INTO customers VALUES
            (1, 'Apex FinTech', 'North America', 'FinTech', '2024-01-15'),
            (2, 'Nordic Health', 'EMEA', 'Healthcare', '2024-02-10'),
            (3, 'Pacific Retail', 'APAC', 'Retail', '2024-03-05'),
            (4, 'CloudScale AI', 'North America', 'SaaS', '2024-04-12'),
            (5, 'EuroPay Group', 'EMEA', 'FinTech', '2024-05-20'),
            (6, 'Sakura Commerce', 'APAC', 'Retail', '2024-06-18'),
            (7, 'MedCore Systems', 'North America', 'Healthcare', '2024-07-02'),
            (8, 'Veloce SaaS', 'EMEA', 'SaaS', '2024-08-14'),
            (9, 'Harbor Logistics', 'APAC', 'Retail', '2024-09-09'),
            (10, 'Summit Capital', 'North America', 'FinTech', '2024-10-01');

        CREATE TABLE subscriptions (
            subscription_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            plan_tier VARCHAR,
            mrr_usd DOUBLE,
            status VARCHAR,
            started_at DATE,
            ended_at DATE
        );

        INSERT INTO subscriptions VALUES
            (101, 1, 'Enterprise', 4500.0, 'active', '2024-01-15', NULL),
            (102, 2, 'Pro', 1200.0, 'active', '2024-02-10', NULL),
            (103, 3, 'Starter', 350.0, 'churned', '2024-03-05', '2024-09-05'),
            (104, 4, 'Enterprise', 5200.0, 'active', '2024-04-12', NULL),
            (105, 5, 'Pro', 1400.0, 'active', '2024-05-20', NULL),
            (106, 6, 'Starter', 350.0, 'churned', '2024-06-18', '2024-11-18'),
            (107, 7, 'Enterprise', 4800.0, 'active', '2024-07-02', NULL),
            (108, 8, 'Pro', 1200.0, 'paused', '2024-08-14', NULL),
            (109, 9, 'Starter', 350.0, 'active', '2024-09-09', NULL),
            (110, 10, 'Enterprise', 6000.0, 'active', '2024-10-01', NULL);

        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            order_date DATE,
            amount_usd DOUBLE,
            status VARCHAR
        );

        INSERT INTO orders VALUES
            (1001, 1, '2025-01-10', 8000.0, 'completed'),
            (1002, 2, '2025-01-18', 2500.0, 'completed'),
            (1003, 3, '2025-01-22', 1200.0, 'cancelled'),
            (1004, 4, '2025-02-04', 9500.0, 'completed'),
            (1005, 5, '2025-02-11', 3000.0, 'refunded'),
            (1006, 6, '2025-02-19', 1800.0, 'completed'),
            (1007, 7, '2025-03-03', 7500.0, 'completed'),
            (1008, 8, '2025-03-14', 2200.0, 'completed'),
            (1009, 9, '2025-03-21', 950.0, 'cancelled'),
            (1010, 10, '2025-03-28', 11000.0, 'completed');
        """
    )


def validate_read_only_sql(sql: str) -> None:
    """Raise ValueError if SQL is not a single read-only SELECT or WITH statement."""
    cleaned = sql.strip().rstrip(";").strip()
    if not cleaned:
        raise ValueError("Generated SQL is empty.")

    if ";" in cleaned:
        raise ValueError("Multiple SQL statements are not allowed.")

    upper = cleaned.upper()
    if not (upper.startswith("SELECT") or upper.startswith("WITH")):
        raise ValueError("Only SELECT or WITH (CTE) queries are permitted.")

    for kw in FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{kw}\b", upper):
            raise ValueError(f"Forbidden SQL keyword detected: {kw}")


def run_query(conn: duckdb.DuckDBPyConnection, sql: str) -> pd.DataFrame:
    """Validate and execute a read-only SQL query against DuckDB."""
    validate_read_only_sql(sql)
    return conn.execute(sql).df()
