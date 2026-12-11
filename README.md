# Olist E-Commerce ELT Pipeline: Snowflake + dbt

ELT pipeline that loads the Olist Brazilian e-commerce dataset into Snowflake
and models it into a star schema with dbt, with automated data quality tests.

## Architecture
CSV (Kaggle) → Python loader → Snowflake RAW → dbt staging (views) → dbt marts (star schema) → Power BI

## Data model
![Lineage](/olist_dbt/docs/images/lineage.png)
- 8 staging models, 6 mart models (4 dimensions, 2 fact tables)
- <N> data tests (unique, not_null, relationships, accepted_values)

## Power BI Dashboard
![Olist Executive Dashboard](/olist_dbt/docs/images/Dashboard.png)

Connected directly to the Snowflake `ANALYTICS.DBT_DEV_MARTS` star schema in Import mode, the executive report tracks sales performance, customer satisfaction, and logistics efficiency across Brazil:

- **Executive KPIs:** 99K total orders, 13.59M BRL total revenue, 12.50 average delivery days, and a 4.09 average customer review score.
- **Revenue Trend:** Line chart tracking `Total Revenue` across years (`2016`–`2018`).
- **Top Product Categories:** Horizontal bar chart ranking top categories by revenue (`dim_products[category_name_en]`), led by `watches_gifts` and `sports_leisure`.
- **Logistics & Late Deliveries:** Column chart analyzing `Late Delivery %` by customer state (`dim_customers[state]`), highlighting higher delay rates in northern and northeastern states such as `AL` (24%) and `MA` (20%).
- **Interactive Slicers:** Filter the entire report dynamically by `Year` (`dim_date[year]`) and `ORDER_STATUS` (`fact_orders[order_status]`).

## Tech stack
Snowflake, dbt Core, Python (pandas, snowflake-connector), Power BI Desktop, Git

## Key findings
Top categories by revenue: health_beauty (1.26M BRL), watches_gifts (1.21M BRL),
bed_bath_table (1.04M BRL).

## Data quality notes
`review_id` is not unique in the source data, so no uniqueness test is applied to it.

## How to run
1. `pip install -r requirements.txt`
2. Create the Snowflake objects (warehouse, databases, role): see `setup.sql`
3. Set SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER, SNOWFLAKE_PASSWORD
4. Copy `profiles.yml.example` to `~/.dbt/profiles.yml`
5. `python load_raw.py`
6. `cd olist_dbt && dbt build`
7. Open Power BI Desktop, connect to Snowflake (`ANALYTICS` → `DBT_DEV_MARTS`) using `BI_ROLE`, and refresh the data model.