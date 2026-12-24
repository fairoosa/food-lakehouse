
from ai.evaluation.run_evaluation import validate_business_logic


def test_question_2_accepts_correct_query():
    sql = """
    SELECT name, total_orders
    FROM main_catalog.food_schema.gold_top_customers
    WHERE total_orders > 5
    ORDER BY total_orders DESC
    LIMIT 10
    """
    valid, message = validate_business_logic(2, sql)
    assert valid is True


def test_question_2_rejects_wrong_filter():
    sql = """
    SELECT name, total_orders
    FROM main_catalog.food_schema.gold_top_customers
    WHERE total_orders > 3
    ORDER BY total_orders DESC
    LIMIT 10
    """
    valid, message = validate_business_logic(2, sql)
    assert valid is False


def test_question_2_rejects_wrong_sorting():
    sql = """
    SELECT name, total_orders
    FROM main_catalog.food_schema.gold_top_customers
    WHERE total_orders > 5
    ORDER BY total_orders ASC
    LIMIT 10
    """
    valid, message = validate_business_logic(2, sql)
    assert valid is False


def test_question_10_accepts_correct_query():
    sql = """
    SELECT week, restaurant_name, revenue, rnk
    FROM main_catalog.food_schema.gold_weekly_restaurant_revenue
    WHERE rnk <= 5
    LIMIT 100
    """
    valid, message = validate_business_logic(10, sql)
    assert valid is True


def test_question_10_rejects_wrong_rank():
    sql = """
    SELECT week, restaurant_name, revenue, rnk
    FROM main_catalog.food_schema.gold_weekly_restaurant_revenue
    WHERE rnk <= 10
    LIMIT 100
    """
    valid, message = validate_business_logic(10, sql)
    assert valid is False


def test_question_10_rejects_global_limit_5():
    sql = """
    SELECT week, restaurant_name, revenue, rnk
    FROM main_catalog.food_schema.gold_weekly_restaurant_revenue
    WHERE rnk <= 5
    LIMIT 5
    """
    valid, message = validate_business_logic(10, sql)
    assert valid is False
