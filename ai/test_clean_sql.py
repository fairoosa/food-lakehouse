from ai.text_to_sql import clean_sql

sample = """```sql
SELECT name FROM main_catalog.food_schema.gold_top_customers LIMIT 5
```"""

result = clean_sql(sample)

print("Cleaned SQL:")
print(result)