
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from .schema import GOLD_SCHEMA
from .sql_validator import validate_sql
from .databricks_client import execute_sql


def clean_sql(text):
    text = text.strip()

    if text.startswith("`"):
        lines = text.splitlines()

        # Remove opening fence, including `sql
        lines = lines[1:]

        # Remove closing fence
        if lines and lines[-1].strip().strip("`") == "":
            lines = lines[:-1]

        text = "\n".join(lines)

    return text.strip()



# Load Gemini API key from your existing .env file
PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")


# Connect to Gemini
client = genai.Client(api_key=api_key)



# Instructions given to Gemini
system_prompt = f"""
You are an expert Spark SQL developer.

Your task is to convert business questions into Spark SQL queries.

Database schema:
{GOLD_SCHEMA}

Rules:
1. Generate only SELECT queries.
2. Use only the tables and columns in the provided schema.
3. Always use fully qualified table names.
4. Do not invent tables or columns.
5. Add LIMIT 100 if the question does not specify a limit.
6. If the question cannot be answered using the schema,
   return exactly: CANNOT_ANSWER
7. Return only SQL. Do not include Markdown code fences
   or explanations.
"""


def generate_sql(question):
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"Business question: {question}",
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0
        )
    )

    return response.text.strip()


if __name__ == "__main__":

    question = input("\nAsk your food data question: ")

    try:
        # Step 1: Generate SQL using Gemini
        generated_sql = generate_sql(question)
        generated_sql = clean_sql(generated_sql)

        print("\nGenerated SQL:")
        print(generated_sql)
         # Step 2: Validate the generated SQL
        validated_sql = validate_sql(generated_sql)

        if validated_sql == "CANNOT_ANSWER":
            print("\nSorry, this question cannot be answered using our Gold tables.")
        else:
            print("\nValidated SQL:")
            print(validated_sql)

            # Step 3: Execute validated SQL in Databricks
            columns, rows = execute_sql(validated_sql)

            # Step 4: Display results
            print("\nQuery Results:")
            print(" | ".join(columns))

            for row in rows:
                print(" | ".join(str(value) for value in row))

    except ValueError as error:
        print(f"\nValidation error: {error}")

    except Exception as error:
        print(f"\nExecution error: {error}")


    
   