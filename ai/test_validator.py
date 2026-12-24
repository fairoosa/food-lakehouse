

from sql_validator import validate_sql


test_queries = [
    # Valid query
    """
    SELECT name, total_orders
    FROM main_catalog.food_schema.gold_top_customers
    ORDER BY total_orders DESC
    """,

    # Invalid: DROP
    """
    DROP TABLE main_catalog.food_schema.gold_top_customers
    """,

    # Invalid: Bronze table
    """
    SELECT *
    FROM main_catalog.food_schema.bronze_orders
    """,

    # Invalid: Multiple statements
    """
    SELECT * FROM main_catalog.food_schema.gold_top_customers;
    DROP TABLE main_catalog.food_schema.gold_top_customers
    """,

    # Unsupported question
    "CANNOT_ANSWER",
]


for index, query in enumerate(test_queries, start=1):

    print(f"\nTEST {index}")

    try:
        result = validate_sql(query)
        print("PASSED")
        print(result)

    except ValueError as error:
        print("REJECTED")
        print(error)
