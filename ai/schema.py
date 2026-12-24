
GOLD_SCHEMA = """
Database: main_catalog.food_schema

This database contains business-ready Gold tables.
Use ONLY the tables and columns listed below.

1. gold_avg_delivery_minutes
   Purpose: Average delivery time grouped by city.
   Columns:
   - city STRING
   - avg_delivery_minutes DOUBLE

2. gold_cancelled_pct
   Purpose: Overall percentage of cancelled orders.
   Columns:
   - cancelled_pct DOUBLE

3. gold_daily_revenue_city
   Purpose: Daily order count and revenue grouped by city.
   Columns:
   - date DATE
   - city STRING
   - orders BIGINT
   - revenue DOUBLE

4. gold_late_restaurants
   Purpose: Restaurants and their number of late deliveries.
   Columns:
   - restaurant_id BIGINT
   - restaurant_name STRING
   - city STRING
   - late_deliveries BIGINT

5. gold_rating_cuisine
   Purpose: Average customer rating and review count by cuisine.
   Columns:
   - cuisine STRING
   - average_rating DOUBLE
   - total_reviews BIGINT

6. gold_revenue_city_comparison
   Purpose: Revenue comparison between customer cities and restaurant cities.
   Columns:
   - customer_city STRING
   - restaurant_city STRING
   - total_orders BIGINT
   - total_revenue DOUBLE

7. gold_top_customers
   Purpose: Customer details and their total order counts.
   Columns:
   - customer_id BIGINT
   - name STRING
   - city STRING
   - total_orders BIGINT

8. gold_weekly_restaurant_revenue
   Purpose: Weekly restaurant revenue and ranking.
   Columns:
   - week TIMESTAMP
   - restaurant_id BIGINT
   - restaurant_name STRING
   - city STRING
   - revenue DOUBLE
   - rnk INT

Important rules:
- Always use the full table name:
  main_catalog.food_schema.table_name
- Use only the listed Gold tables and columns.
- Do not invent table names or column names.
- If a question cannot be answered using these tables,
  return CANNOT_ANSWER.
"""


# Structured schema for SQL validation
TABLE_COLUMNS = {
    "gold_avg_delivery_minutes": {
        "city",
        "avg_delivery_minutes",
    },

    "gold_cancelled_pct": {
        "cancelled_pct",
    },

    "gold_daily_revenue_city": {
        "date",
        "city",
        "orders",
        "revenue",
    },

    "gold_late_restaurants": {
        "restaurant_id",
        "restaurant_name",
        "city",
        "late_deliveries",
    },

    "gold_rating_cuisine": {
        "cuisine",
        "average_rating",
        "total_reviews",
    },

    "gold_revenue_city_comparison": {
        "customer_city",
        "restaurant_city",
        "total_orders",
        "total_revenue",
    },

    "gold_top_customers": {
        "customer_id",
        "name",
        "city",
        "total_orders",
        "current_city",
    },

    "gold_weekly_restaurant_revenue": {
        "week",
        "restaurant_id",
        "restaurant_name",
        "city",
        "revenue",
        "rnk",
    },
}
