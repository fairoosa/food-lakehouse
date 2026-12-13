



# Silver Layer

## What Silver Is

Silver is the cleaned and transformed version of the Bronze data. I remove duplicates, fix data types, standardize values, and handle null values. This makes the data accurate and ready for analysis.

## How It Works

- Silver reads data from the Bronze Delta tables.
- I remove duplicate records using `row_number()` and a Window function.
- I keep the latest record based on `ingest_time`.
- I convert string columns into proper date and timestamp types.
- I standardize order status using `upper()` and `trim()`.
- I handle null values, such as replacing missing customer cities with `"Unknown"`.
- I calculate `delivery_minutes` using picked time and delivered time.
- I use a reusable `upsert()` function (Delta `MERGE`) to create or update Silver tables.

**Silver tables:** `silver_orders`, `silver_customers`, `silver_restaurants`, `silver_deliveries`, `silver_reviews`

## Why Remove Duplicates?

- Duplicates inflate revenue and order counts.
- `row_number()` over the key, ordered by `ingest_time` descending, keeps only the latest copy.

## Why Fix Data Types?

- Date filtering and time calculations need real date and timestamp types, not strings.
- I use `to_date()` and `to_timestamp()`.

## Why Handle Null Values?

- Nulls can break calculations.
- Missing customer city becomes `"Unknown"`.
- Missing order amount stays null, and I add an `amount_missing` flag, so the problem is visible and not hidden by a made-up value.

## MERGE / UPSERT

- If a record already exists in the Silver table, it is updated.
- If it does not exist, it is inserted.
- A rerun gives the same result (idempotent), so no duplicates are created.

```python
from delta.tables import DeltaTable

def upsert(df, table, key):
    if not spark.catalog.tableExists(T(table)):
        df.write.format("delta").saveAsTable(T(table))
    else:
        (DeltaTable.forName(spark, T(table)).alias("t")
            .merge(df.alias("s"), f"t.{key} = s.{key}")
            .whenMatchedUpdateAll()
            .whenNotMatchedInsertAll()
            .execute())
```

## Results

| Table | Silver Count | Notes |
|---|---:|---|
| silver_orders | 10,000 | Generator created 10,000 unique orders. Duplicates removed. |
| silver_customers | 1,000 | 1,000 unique customers. Null cities set to "Unknown". |
| silver_restaurants | 100 | 100 unique restaurants. |
| silver_deliveries | 8,518 | Only delivered orders (about 85%) have a delivery row. |
| silver_reviews | 349 | About 4% of delivered orders have a review. |

**Bronze vs Silver (orders):** bronze ___ rows, silver 10,000 rows, so ___ duplicate orders were removed.
*(Fill in with: `spark.table(T("bronze_orders")).count()`)*

## Validation

- Bronze distinct order count matches the Silver order count.
- No duplicate primary keys in Silver tables.
- Reran the upsert: counts stayed the same (idempotent).

## Problems Found and Solved

1. **SyntaxError while chaining PySpark methods across lines.**
   Fix: wrapped the whole expression in outer parentheses.
2. **Used `delivery_id` to dedupe deliveries.**
   Fix: the dataset has `order_id`, so the Window partition key was changed.
3. **Typo `withColmn()`.**
   Fix: corrected to `withColumn()`.
4. **MERGE syntax error from a missing f-string** in the first version of `upsert`.
   Fix: used `f"""..."""` to insert the table name and key.
5. **`DELTA_MERGE_UNRESOLVED_EXPRESSION` when merging customers.**
   Cause: the shared temp view `updates` still held the orders data, so customers were merged against the wrong source.
   Fix: rewrote `upsert` with `DeltaTable.forName(...).merge(df.alias("s"), ...)`, which uses the DataFrame directly, with no temp view.

## Decision: reviews

Only 349 reviews and 6 sample sentences is thin for the RAG part. Before the AI phase, raise the review rate in the generator to `0.4`, add more review sentences, and rerun bronze and silver.

## Interview line

"Silver removes duplicates with `row_number` over the latest `ingest_time`, fixes types, handles nulls, and writes with `MERGE`, so a rerun gives the same result."

## Next: Gold

Star schema (`fact_orders`, `dim_customers`, `dim_restaurants`, `dim_date`), SCD Type 2, and aggregates for the 8 business questions.