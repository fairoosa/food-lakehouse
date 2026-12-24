import pytest

from ai.sql_validator import validate_sql


def test_valid_select():
    sql = """
    SELECT name
    FROM main_catalog.food_schema.gold_top_customers
    """

    result = validate_sql(sql)

    assert "LIMIT 100" in result.upper()


def test_custom_limit():
    sql = """
    SELECT name
    FROM main_catalog.food_schema.gold_top_customers
    LIMIT 5
    """

    result = validate_sql(sql)

    assert "LIMIT 5" in result.upper()


def test_maximum_limit():
    sql = """
    SELECT name
    FROM main_catalog.food_schema.gold_top_customers
    LIMIT 1000000
    """

    result = validate_sql(sql)

    assert "LIMIT 100" in result.upper()


def test_reject_drop():
    sql = "DROP TABLE main_catalog.food_schema.gold_top_customers"

    with pytest.raises(ValueError):
        validate_sql(sql)


def test_reject_bronze_table():
    sql = """
    SELECT *
    FROM main_catalog.food_schema.bronze_customers
    """

    with pytest.raises(ValueError):
        validate_sql(sql)


def test_reject_multiple_statements():
    sql = """
    SELECT * FROM main_catalog.food_schema.gold_top_customers;
    DROP TABLE customers
    """

    with pytest.raises(ValueError):
        validate_sql(sql)


def test_reject_calculated_limit():
    sql = """
    SELECT name
    FROM main_catalog.food_schema.gold_top_customers
    LIMIT 5 + 5
    """

    with pytest.raises(ValueError):
        validate_sql(sql)

def test_valid_cte():
    sql = """
    WITH customer_summary AS (
        SELECT name, total_orders
        FROM main_catalog.food_schema.gold_top_customers
    )
    SELECT * FROM customer_summary
    """

    result = validate_sql(sql)

    assert "LIMIT 100" in result.upper()


def test_reject_bronze_table_inside_cte():
    sql = """
    WITH customer_summary AS (
        SELECT *
        FROM main_catalog.food_schema.bronze_customers
    )
    SELECT * FROM customer_summary
    """

    with pytest.raises(ValueError):
        validate_sql(sql)

def test_valid_column():
    sql = """
    SELECT name, total_orders
    FROM main_catalog.food_schema.gold_top_customers
    """

    result = validate_sql(sql)

    assert "gold_top_customers" in result


def test_reject_invalid_column():
    sql = """
    SELECT name, salary
    FROM main_catalog.food_schema.gold_top_customers
    """

    with pytest.raises(ValueError, match="Invalid column"):
        validate_sql(sql)


def test_valid_column_with_alias():
    sql = """
    SELECT c.name, c.total_orders
    FROM main_catalog.food_schema.gold_top_customers AS c
    """

    result = validate_sql(sql)

    assert "gold_top_customers" in result


def test_valid_join_columns():
    sql = """
    SELECT
        c.name,
        d.avg_delivery_minutes
    FROM main_catalog.food_schema.gold_top_customers c
    JOIN main_catalog.food_schema.gold_avg_delivery_minutes d
        ON c.city = d.city
    """

    result = validate_sql(sql)

    assert "gold_top_customers" in result
    assert "gold_avg_delivery_minutes" in result


def test_reject_ambiguous_column():
    sql = """
    SELECT city
    FROM main_catalog.food_schema.gold_top_customers c
    JOIN main_catalog.food_schema.gold_avg_delivery_minutes d
        ON c.city = d.city
    """

    with pytest.raises(ValueError, match="Ambiguous column"):
        validate_sql(sql)

def test_valid_cte_columns():
    sql = """
    WITH customer_summary AS (
        SELECT name, total_orders
        FROM main_catalog.food_schema.gold_top_customers
    )
    SELECT name, total_orders
    FROM customer_summary
    """

    result = validate_sql(sql)

    assert "customer_summary" in result

def test_reject_invalid_cte_column():
    sql = """
    WITH customer_summary AS (
        SELECT name, total_orders
        FROM main_catalog.food_schema.gold_top_customers
    )
    SELECT salary
    FROM customer_summary
    """

    with pytest.raises(ValueError, match="Invalid column"):
        validate_sql(sql)

def test_valid_subquery_columns():
    sql = """
    SELECT customer_data.name
    FROM (
        SELECT name, total_orders
        FROM main_catalog.food_schema.gold_top_customers
    ) AS customer_data
    """

    result = validate_sql(sql)

    assert "gold_top_customers" in result

def test_reject_invalid_subquery_column():
    sql = """
    SELECT customer_data.salary
    FROM (
        SELECT name, total_orders
        FROM main_catalog.food_schema.gold_top_customers
    ) AS customer_data
    """

    with pytest.raises(ValueError, match="Invalid column"):
        validate_sql(sql)

def test_reject_delete():
    sql = """
    DELETE FROM main_catalog.food_schema.gold_top_customers
    """

    with pytest.raises(ValueError):
        validate_sql(sql)

def test_reject_update():
    sql = """
    UPDATE main_catalog.food_schema.gold_top_customers
    SET total_orders = 100
    """

    with pytest.raises(ValueError):
        validate_sql(sql)

def test_reject_select_without_table():
    sql = """
    SELECT 1
    """

    with pytest.raises(ValueError, match="allowed Gold table"):
        validate_sql(sql)