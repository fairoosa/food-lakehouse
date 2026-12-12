# Bronze Layer

## What bronze is
Bronze is the raw copy of the source data. Nothing is cleaned here, so
duplicates and nulls stay. I add two columns:
- `ingest_time`: when the row was loaded
- `source_file`: which file the row came from

This lets me audit or replay the data at any time.

## How it works
- JSON files land in a Unity Catalog Volume: `main_catalog.food_schema.food_data`
- Spark Structured Streaming reads them with `readStream`
- Output goes to Delta tables: `bronze_orders`, `bronze_customers`,
  `bronze_restaurants`, `bronze_deliveries`, `bronze_reviews`
- One reusable `ingest(name)` function loads all five tables

## Why explicit schema (StructType)
- Types stay the same on every run
- Spark does not scan the data to guess types, so it is faster
- Bad data cannot silently change a column type
- Time columns stay as strings in bronze, and I convert them in silver

## Checkpoint
The checkpoint folder remembers which files were already processed.
- With checkpoint: only new files are read (incremental load)
- Without it: every file is read again and the rows are loaded twice
- I only delete a checkpoint while testing, never in a real pipeline

## Trigger
`trigger(availableNow=True)` processes everything available, then stops.
It gives incremental loading with the cost of a batch job.

## Results
| Table | Row count | Notes |
|---|---|---|
| bronze_orders | ___ | above 10,000 because of duplicates |
| bronze_customers | ___ | has duplicates and null cities |
| bronze_restaurants | ___ | |
| bronze_deliveries | ___ | |
| bronze_reviews | ___ | |

Incremental test: I added one new file (___ rows). Count went from ___ to ___.
Only the new file was read, because of the checkpoint.

## Problems found (to fix in silver)
1. Duplicate rows in orders and customers
2. Null city in customers
3. Null amount in orders
4. Times are strings, not timestamps

## Problems I hit
- `TABLE_OR_VIEW_NOT_FOUND` on `bronze_orders`. The stream was still running,
  and the table was in a different schema. Fix: use the full name
  `catalog.schema.table` and call `awaitTermination()`.