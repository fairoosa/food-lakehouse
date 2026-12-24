
import json
import time
from pathlib import Path

import sqlglot
from sqlglot import exp

from ai.text_to_sql import generate_sql, clean_sql
from ai.sql_validator import validate_sql
from ai.databricks_client import execute_sql


# --------------------------------------------------
# 1. File configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

QUESTIONS_FILE = (
    PROJECT_ROOT / "ai" / "evaluation" / "questions.json"
)


# --------------------------------------------------
# 2. Generate SQL with retry mechanism
# --------------------------------------------------

def generate_sql_with_retry(question, max_attempts=3):

    for attempt in range(1, max_attempts + 1):

        try:
            print(f"Gemini attempt: {attempt}/{max_attempts}")

            return generate_sql(question)

        except Exception as error:

            error_message = str(error).upper()

            # Retry only temporary Gemini availability errors
            if any(code in error_message for code in ["503", "UNAVAILABLE", "429","RESOURCE_EXHAUSTED"]):

                if attempt == max_attempts:
                    raise

                wait_time = 2 ** attempt

                print(
                    f"Gemini temporarily unavailable. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

            else:
                raise


# --------------------------------------------------
# 3. Evaluate all questions
# --------------------------------------------------

def evaluate_questions():

    # Read questions from JSON
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
        questions = json.load(file)

    total = len(questions)

    passed = 0
    failed = 0
    errors = 0

    print(f"\nTotal questions: {total}")
    print("\nStarting Text-to-SQL evaluation...\n")

    # Process each question
    for item in questions:

        question_id = item["id"]
        question = item["question"]
        expected_table = item["expected_table"].lower()
        expected_columns = {col.lower() for col in item["expected_columns"]}

        print("\n" + "=" * 60)
        print(f"Question {question_id}: {question}")

        try:

            # Step 1: Generate SQL using Gemini
            generated_sql = generate_sql_with_retry(question)

            # Step 2: Clean Markdown formatting
            generated_sql = clean_sql(generated_sql)

            print("\nGenerated SQL:")
            print(generated_sql)

            # Step 3: Validate generated SQL
            validated_sql = validate_sql(generated_sql)

            if validated_sql == "CANNOT_ANSWER":
                print("Status: FAILED - Gemini cannot answer")
                failed += 1
                continue

            logic_valid, logic_message = validate_business_logic(
                question_id,
                validated_sql
            )

            print(f"Business logic: {logic_message}")

            if not logic_valid:
                print("Status: FAILED - Business logic check failed")
                failed += 1
                continue


            # Step 4: Parse SQL and extract table names
            parsed_sql = sqlglot.parse_one(
                validated_sql,
                read="spark"
            )

            actual_tables = {
                table.name.lower()
                for table in parsed_sql.find_all(exp.Table)
            }

            # Step 5: Execute SQL against Databricks
            columns, rows = execute_sql(validated_sql)

            actual_columns = {col.lower() for col in columns}

            print("\nExecution: SUCCESS")
            print(f"Returned rows: {len(rows)}")

            # Step 6: Compare expected and actual tables
            table_match = expected_table in actual_tables
            columns_match = expected_columns.issubset(actual_columns)

            if table_match and columns_match:

                print("\nStatus: PASSED")
                print(f"Expected table: {expected_table}")
                print(f"Actual tables: {actual_tables}")
                print(f"Expected columns: {expected_columns}")
                print(f"Actual columns: {actual_columns}")

                passed += 1

            else:

                if not table_match:
                    print(f"Expected table: {expected_table}")
                    print(f"Actual tables: {actual_tables}")

                if not columns_match:
                    missing_columns = expected_columns - actual_columns
                    print(f"Missing columns: {missing_columns}")
                failed += 1

        except Exception as error:

            print(f"\nStatus: ERROR - {error}")

            errors += 1

    # --------------------------------------------------
    # 4. Final evaluation summary
    # --------------------------------------------------

    evaluated = passed + failed

    accuracy = (
        passed / evaluated * 100
        if evaluated > 0
        else 0
    )

    print("\n" + "=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)

    print(f"Total questions: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"API / execution errors: {errors}")
    print(f"Successfully evaluated: {evaluated}")
    print(f"Query correctness proxy (table + columns + business checks): {accuracy:.2f}%")



def validate_business_logic(question_id, validated_sql):
    parsed_sql = sqlglot.parse_one(validated_sql, read="spark")

    if question_id == 2:
        # Check total_orders > 5
        repeat_customer_filter = any(
            isinstance(condition, exp.GT)
            and isinstance(condition.this, exp.Column)
            and condition.this.name.lower() == "total_orders"
            and isinstance(condition.expression, exp.Literal)
            and condition.expression.is_int
            and int(condition.expression.this) == 5
            for condition in parsed_sql.find_all(exp.GT)
        )

        if not repeat_customer_filter:
            return False, "Missing total_orders > 5 condition"

        # Check ORDER BY total_orders DESC
        order = parsed_sql.args.get("order")

        descending_order = (
            order is not None
            and any(
                isinstance(item.this, exp.Column)
                and item.this.name.lower() == "total_orders"
                and item.args.get("desc") is True
                for item in order.expressions
            )
        )

        if not descending_order:
            return False, "Missing ORDER BY total_orders DESC"

    if question_id == 10:
        rank_filter = any(
            isinstance(condition, exp.LTE)
            and isinstance(condition.this, exp.Column)
            and condition.this.name.lower() == "rnk"
            and isinstance(condition.expression, exp.Literal)
            and condition.expression.is_int
            and int(condition.expression.this) == 5
            for condition in parsed_sql.find_all(exp.LTE)
        )

        if not rank_filter:
            return False, "Missing rnk <= 5 condition"

        limit = parsed_sql.args.get("limit")

        if limit is not None:
            limit_value = limit.expression

            if (
                isinstance(limit_value, exp.Literal)
                and limit_value.is_int
                and int(limit_value.this) == 5
            ):
                return False, "Global LIMIT 5 is not allowed"

    return True, "Business logic validated"

# --------------------------------------------------
# 5. Main entry point
# --------------------------------------------------

if __name__ == "__main__":
    evaluate_questions()
