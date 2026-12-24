import sqlglot
from sqlglot import exp

from ai.schema import TABLE_COLUMNS
from sqlglot.optimizer.scope import traverse_scope

# Only these 8 Gold tables are allowed
ALLOWED_TABLES = {
    "gold_avg_delivery_minutes",
    "gold_cancelled_pct",
    "gold_daily_revenue_city",
    "gold_late_restaurants",
    "gold_rating_cuisine",
    "gold_revenue_city_comparison",
    "gold_top_customers",
    "gold_weekly_restaurant_revenue",
}


def validate_columns(parsed_sql):

    # Check each SELECT scope, including SELECT statements inside CTEs
    for scope in traverse_scope(parsed_sql):

        sources = scope.sources

        # Collect SELECT aliases, such as:
        # SELECT SUM(revenue) AS total 
        # set comprehension
        select_aliases = {
            projection.alias.lower()
            for projection in scope.expression.selects
            if projection.alias
        }

        for column in scope.columns:

            column_name = column.name.lower()

            # Allow SELECT * and COUNT(*)
            if column_name == "*":
                continue

            # Allow references to SELECT aliases
            if not column.table and column_name in select_aliases:
                continue

            # Find the table or CTE referenced by this column
            if column.table:
                source = sources.get(column.table.lower())

                if source is None:
                    raise ValueError(
                        f"Unknown table alias: {column.table}"
                    )

                candidate_sources = [source]

            else:
                candidate_sources = list(sources.values())

            matching_sources = []

            for source in candidate_sources:

                # A normal Gold table
                if isinstance(source, exp.Table):

                    table_name = source.name.lower()
                    allowed_columns = TABLE_COLUMNS.get(table_name, set())

                    if column_name in allowed_columns:
                        matching_sources.append(table_name)

                # A CTE or subquery
                else:
                    output_columns = {
                        name.lower()
                        for name in source.expression.named_selects
                        if name != "*"
                    }

                    if column_name in output_columns:
                        matching_sources.append("CTE/subquery")

            if not matching_sources:
                raise ValueError(
                    f"Invalid column: {column_name}"
                )

            if len(matching_sources) > 1:
                raise ValueError(
                    f"Ambiguous column: {column_name}"
                )              


CATALOG = "main_catalog"
SCHEMA = "food_schema"

def validate_sql(sql):

    # 1. Check empty SQL
    if not sql or not sql.strip():
        raise ValueError("SQL query is empty")

    sql = sql.strip()

    # 2. Handle unsupported questions
    if sql.upper() == "CANNOT_ANSWER":
        return "CANNOT_ANSWER"

    # 3. Parse SQL using Spark SQL dialect
    try:
        statements = sqlglot.parse(sql, read="spark")
    except Exception as error:
        raise ValueError(f"Invalid SQL syntax: {error}")

    # 4. Only one SQL statement is allowed
    if len(statements) != 1 or statements[0] is None:
        raise ValueError("Multiple SQL statements are not allowed")

    parsed_sql = statements[0]

    # 5. Only SELECT queries are allowed
    if not isinstance(parsed_sql, (exp.Select, exp.Union)):
        raise ValueError("Only SELECT queries are allowed")

    # 6. Reject SELECT INTO
    if any(parsed_sql.find_all(exp.Into)):
        raise ValueError("SELECT INTO is not allowed")

    # 7. Check all referenced tables
    tables = list(parsed_sql.find_all(exp.Table))

    if not tables:
        raise ValueError("Query must reference an allowed Gold table")

    # Collect all CTE names
    cte_names = {
        cte.alias_or_name.lower()
        for cte in parsed_sql.find_all(exp.CTE)
    }

    for table in tables:

        table_name = table.name.lower()
        catalog = (table.catalog or "").lower()
        schema = (table.db or "").lower()

        # Allow references to CTEs without catalog/schema
        if not catalog and not schema and table_name in cte_names:
            continue

        if (
            catalog != CATALOG
            or schema != SCHEMA
            or table_name not in ALLOWED_TABLES
        ):
            raise ValueError(
                f"Table is not allowed: {table.sql(dialect='spark')}"
            )
    validate_columns(parsed_sql)
    # 8. Add LIMIT 100 if no LIMIT exists
    limit_expression = parsed_sql.args.get("limit")

    if limit_expression is None:
        parsed_sql = parsed_sql.limit(100)
    else:
        limit_value = limit_expression.expression

        if isinstance(limit_value, exp.Literal) and limit_value.is_int:
            requested_limit = int(limit_value.this)
            
            if requested_limit > 100:
                parsed_sql = parsed_sql.limit(100)
        
        else:
            raise ValueError("LIMIT value must be an integer")

    # Return validated Spark SQL
    return parsed_sql.sql(dialect="spark")
