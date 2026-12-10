# Olist E-Commerce ELT Pipeline: Snowflake + dbt

ELT pipeline that loads the Olist Brazilian e-commerce dataset into Snowflake
and models it into a star schema with dbt, with automated data quality tests.

## Architecture
CSV (Kaggle) → Python loader → Snowflake RAW → dbt staging (views) → dbt marts (star schema)

## Data model
![Lineage](/olist_dbt/docs/images/lineage.png)
- 8 staging models, 6 mart models (4 dimensions, 2 fact tables)
- <N> data tests (unique, not_null, relationships, accepted_values)

## Tech stack
Snowflake, dbt Core, Python (pandas, snowflake-connector), Git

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