# Gold Layer – Star Schema and Business Aggregations

## 1. Star Schema

The Gold layer organizes cleaned Silver data into a star schema.

- **Fact table:** `fact_orders`
- **Dimension tables:**
  - `dim_customers`
  - `dim_restaurants`
  - `dim_date`

The fact table stores business events and measures. Dimension tables provide descriptive information for analysis.

## 2. Slowly Changing Dimension Type 2 (SCD2)

SCD Type 2 preserves historical changes instead of overwriting existing records.

For example, when a customer moves from Kochi to Chennai:
- The old Kochi record is marked as not current.
- A new Chennai record is inserted.
- Both versions are maintained in the dimension table.

Important columns:
- `customer_key`
- `customer_id`
- `effective_from`
- `effective_to`
- `is_current`

## 3. Point-in-Time Join

The fact table joins with the customer dimension using a time range.

This ensures that each order is connected to the customer version that was valid when the order occurred.

## 4. Fact Table Validation

Record your actual results here:

| Validation | Result |
|---|---:|
| Total fact orders | 10,000 |
| Null customer keys | 0 |
| Null restaurant keys | 0 |
| Duplicate order IDs | 0 |

## 5. SCD2 Testing

Tested by changing customer 1's city to Testville.

Expected result:
- Old city record: `is_current = false`
- New city record: `is_current = true`

The MERGE was rerun to test idempotency.

## 6. Gold Business Aggregations

Created the following Gold aggregate tables:

1. `gold_daily_revenue_city`
2. `gold_weekly_restaurant_revenue`
3. `gold_top_restaurants_weekly`
4. `gold_delivery_time_city`
5. `gold_late_restaurants`
6. `gold_rating_cuisine`
7. `gold_revenue_city_comparison`
8. `top_customers`

## 7. Problems Found and Fixed

1. Understanding SCD Type 2 staging
Doubt: Why do we create two copies of changed customer records using unionByName()?

What we learned:
- First copy uses merge_key = customer_id to match the existing record.
- Second copy uses merge_key = NULL to avoid matching and insert a new version.
- The MERGE closes the old record and inserts the new record.
Fix: Understood how staging helps perform both operations in one MERGE.
2. Understanding date_trunc()
Doubt: What does date_trunc('week', d.date) mean?

What we learned: It groups dates into weeks by returning the Monday starting date of each week.

Fix: Used date_trunc() to calculate weekly restaurant revenue.

## 8. Sample Results


## 8. Sample Results

### 1. Revenue by Customer City vs Restaurant City

| customer_city | restaurant_city | total_orders | total_revenue |
|---|---|---:|---:|
| Kochi | Delhi | 421 | 351701.69 |
| Delhi | Delhi | 439 | 342371.51 |
| Delhi | Mumbai | 351 | 291204.64 |
| Kochi | Mumbai | 356 | 280875.43 |
| Hyderabad | Mumbai | 340 | 273840.25 |

**Observation:** Kochi customers ordering from Delhi restaurants generated the highest revenue among the displayed city combinations.

### 2. Average Rating per Cuisine

| cuisine | average_rating | total_reviews |
|---|---:|---:|
| North Indian | 3.35 | 49 |
| South Indian | 3.28 | 79 |
| Desserts | 3.16 | 75 |
| Chinese | 3.08 | 48 |
| Pizza | 2.92 | 63 |

**Observation:** North Indian cuisine has the highest average rating (3.35) among the displayed cuisines.

### 3. Restaurants with the Most Late Deliveries

| restaurant_id | restaurant_name | city | late_deliveries |
|---:|---|---|---:|
| 2 | Kashyap, Shan and... | Mumbai | 115 |
| 3 | Shetty-Bedi Kitchen | Hyderabad | 105 |
| 1 | Borde, Chaudhuri ... | Chennai | 105 |
| 5 | Parsa-Munshi Kitchen | Delhi | 103 |
| 4 | Ghosh Inc Kitchen | Delhi | 83 |

**Observation:** Restaurant ID 2 in Mumbai has the highest number of late deliveries among the displayed restaurants, with 115 late deliveries.

