<div align="center">

# Olist E-Commerce ELT Pipeline

### Snowflake · dbt · Airflow (Cosmos) · Power BI

End-to-end data engineering project: raw e-commerce data is loaded into Snowflake, modeled into a tested star schema with dbt, orchestrated daily by Airflow, and served to an executive Power BI dashboard.

![Snowflake](https://img.shields.io/badge/Snowflake-29B5E8?logo=snowflake&logoColor=white)
![dbt](https://img.shields.io/badge/dbt-FF694B?logo=dbt&logoColor=white)
![Apache Airflow](https://img.shields.io/badge/Apache%20Airflow-017CEE?logo=apacheairflow&logoColor=white)
![Astronomer Cosmos](https://img.shields.io/badge/Astronomer-Cosmos-0B1F3A)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?logo=powerbi&logoColor=black)

[Overview](#overview) · [Architecture](#architecture) · [Data Model](#data-model) · [Orchestration](#orchestration) · [Dashboard](#power-bi-dashboard) · [Getting Started](#getting-started)

</div>

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Tech Stack](#tech-stack)
4. [Project Structure](#project-structure)
5. [Data Model](#data-model)
6. [Data Dictionary](#data-dictionary)
7. [dbt Features](#dbt-features)
8. [Data Quality and Testing](#data-quality-and-testing)
9. [Orchestration](#orchestration)
10. [Power BI Dashboard](#power-bi-dashboard)
11. [Key Findings](#key-findings)
12. [Getting Started](#getting-started)
13. [Roadmap](#roadmap)
14. [Author](#author)

---

## Overview

This project builds a production-style **ELT pipeline** on the public [Olist Brazilian E-Commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (orders, customers, items, payments, reviews, products, sellers).

| Stage | What happens | Tool |
|---|---|---|
| **Extract and Load** | CSV files are loaded as raw text into Snowflake | Python (`pandas`, `snowflake-connector`) |
| **Transform** | Raw tables are cleaned (staging) and modeled into a star schema (marts) | dbt Core |
| **Test** | Keys, relationships and accepted values are validated on every run | dbt tests |
| **Orchestrate** | Load then transform, on a daily schedule, one task per dbt model | Airflow + Astronomer Cosmos (Docker) |
| **Serve** | Executive dashboard on the marts | Power BI |

---

## Architecture

```mermaid
flowchart LR
    subgraph SRC["Source"]
        CSV["Olist CSV files<br/>(Kaggle)"]
    end

    subgraph SF["Snowflake"]
        RAW["RAW.OLIST<br/>raw tables"]
        STG["ANALYTICS<br/>staging views (8)"]
        MART["ANALYTICS<br/>marts: star schema (6)"]
        SNAP["Snapshot<br/>customer history (SCD2)"]
    end

    PBI["Power BI<br/>executive dashboard"]
    AF["Airflow + Cosmos<br/>daily at 06:00"]

    CSV -->|"load_raw.py"| RAW
    RAW -->|"dbt"| STG
    STG --> MART
    STG --> SNAP
    MART -->|"BI_ROLE (read-only)"| PBI

    AF -.->|"1. load"| RAW
    AF -.->|"2. dbt models + tests"| STG
```

**Design choices**

- **ELT, not ETL:** data lands untouched in `RAW` (all columns as text) and every transformation is versioned SQL in dbt.
- **Layers:** `RAW` (as received) → `staging` (renamed and typed, views) → `marts` (star schema, tables).
- **Least privilege:** dbt builds with `DBT_ROLE`, Power BI reads with a separate read-only `BI_ROLE`.
- **No secrets in the repo:** credentials come from environment variables.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Data warehouse | Snowflake |
| Transformation and testing | dbt Core (`dbt-snowflake`) |
| Ingestion | Python 3, pandas, `snowflake-connector-python` |
| Orchestration | Apache Airflow 2.10.5, Astronomer Cosmos 1.15 |
| Containerization | Docker, Docker Compose |
| BI | Power BI Desktop |
| Version control | Git, GitHub |

---

## Project Structure

| Path | Purpose |
|---|---|
| `load_raw.py` | Loads the CSV files from `data/` into `RAW.OLIST` (reads credentials from environment variables) |
| `requirements.txt` | Python dependencies (`dbt-snowflake`, `snowflake-connector-python[pandas]`) |
| `profiles.yml.example` | Template of the dbt connection profile (no real values) |
| `setup.sql` | Snowflake setup: warehouse, databases, roles and grants |
| `data/` | Olist CSV files (not versioned, see `.gitignore`) |
| `olist_dbt/dbt_project.yml` | dbt project configuration (layer materializations and schemas) |
| `olist_dbt/models/staging/` | 8 staging models (`stg_*.sql`), `sources.yml` and `schema.yml` (tests) |
| `olist_dbt/models/marts/` | 4 dimensions, 2 fact tables and their tests |
| `olist_dbt/snapshots/` | `customers_snapshot.yml` (history of customer changes) |
| `olist_dbt/docs/images/` | Screenshots used in this README |
| `airflow/Dockerfile` | Airflow 2.10.5 image with dbt (own virtualenv) and Cosmos |
| `airflow/docker-compose.yml` | Local Airflow service, mounts the project folder |
| `airflow/dags/olist_pipeline.py` | The DAG: `load_raw` then the dbt project as a Cosmos task group |
| `airflow/dbt_profiles/profiles.yml` | dbt profile for the container (values come from environment variables) |
| `airflow/.env` | Credentials for the container (not versioned) |

---

## Data Model

The marts follow a **star schema** with two fact tables at different grains sharing the same dimensions.

![dbt lineage graph](olist_dbt/docs/images/lineage.png)

```mermaid
erDiagram
    DIM_CUSTOMERS ||--o{ FACT_ORDERS : "customer_key"
    DIM_DATE ||--o{ FACT_ORDERS : "date_key"
    DIM_DATE ||--o{ FACT_ORDER_ITEMS : "date_key"
    DIM_PRODUCTS ||--o{ FACT_ORDER_ITEMS : "product_key"
    DIM_SELLERS ||--o{ FACT_ORDER_ITEMS : "seller_key"
```

- **8 staging models:** `stg_orders`, `stg_customers`, `stg_order_items`, `stg_payments`, `stg_reviews`, `stg_products`, `stg_sellers`, `stg_category_translation`
- **6 mart models:** 4 dimensions (`dim_customers`, `dim_products`, `dim_sellers`, `dim_date`) and 2 facts (`fact_orders`, `fact_order_items`)
- **33 data tests:** `unique`, `not_null`, `relationships`, `accepted_values`

Two modeling decisions worth noting:

- In Olist, `customer_id` changes with every order, while `customer_unique_id` identifies the real person. `dim_customers` is therefore built at the **person level** (one row per `customer_unique_id`).
- Items, payments and reviews are **aggregated to the order level before joining** in `fact_orders`. Joining them directly would duplicate rows and inflate revenue.

---

## Data Dictionary

### `fact_orders` (grain: one row per order)

| Column | Type | Description |
|---|---|---|
| `order_id` | text | Unique order identifier (primary key) |
| `customer_key` | text | Foreign key to `dim_customers` |
| `order_date_key` | date | Purchase date, foreign key to `dim_date` |
| `order_status` | text | Order status (delivered, shipped, canceled, ...) |
| `items_count` | number | Number of items in the order |
| `items_revenue` | number | Sum of item prices (BRL) |
| `freight_value` | number | Sum of freight costs (BRL) |
| `payment_value` | number | Total amount paid (BRL) |
| `review_score` | number | Average review score (1 to 5) |
| `delivery_days` | number | Days between purchase and delivery |
| `is_late` | boolean | `true` if delivered after the estimated date |

### `fact_order_items` (grain: one row per item of an order, incremental)

| Column | Type | Description |
|---|---|---|
| `order_item_key` | text | `order_id-order_item_number` (primary key) |
| `order_id` | text | Order identifier |
| `order_item_number` | number | Position of the item in the order |
| `product_key` | text | Foreign key to `dim_products` |
| `seller_key` | text | Foreign key to `dim_sellers` |
| `order_date_key` | date | Purchase date, foreign key to `dim_date` |
| `price` | number | Item price (BRL) |
| `freight_value` | number | Freight cost for the item (BRL) |

### Dimensions

| Table | Column | Description |
|---|---|---|
| `dim_customers` | `customer_key` | `customer_unique_id`, one row per person |
| | `zip_code_prefix`, `city`, `state` | Customer location |
| `dim_products` | `product_key` | Product identifier |
| | `category_name`, `category_name_en` | Category in Portuguese and English (`unknown` if missing) |
| | `weight_g`, `length_cm`, `height_cm`, `width_cm`, `photos_qty` | Physical attributes |
| `dim_sellers` | `seller_key` | Seller identifier |
| | `zip_code_prefix`, `city`, `state` | Seller location |
| `dim_date` | `date_key` | Calendar date (generated in Snowflake, 2016 onward) |
| | `year`, `quarter`, `month`, `month_name` | Calendar attributes |
| | `day_of_week`, `day_name`, `is_weekend` | Day attributes |

---

## dbt Features

| Feature | Where | What it shows |
|---|---|---|
| Sources and `source()` | `models/staging/sources.yml` | Raw tables declared once, referenced everywhere |
| Layered models and `ref()` | `staging` then `marts` | Automatic dependency graph and run order |
| Materializations | views (staging), tables (marts) | Choosing storage per layer |
| **Incremental model** | `fact_order_items` | `merge` on `order_item_key` with a 3-day lookback for late data |
| **Snapshot (SCD Type 2)** | `customers_snapshot` | History of city, state and zip code changes (`dbt_valid_from`, `dbt_valid_to`) |
| Generic tests | `schema.yml` files | Data quality checks on every build |
| Documentation | `dbt docs generate` | Lineage graph shown above |

---

## Data Quality and Testing

Every `dbt build` runs the models and their tests in dependency order. Typical checks:

```yaml
- name: fact_order_items
  columns:
    - name: order_item_key
      data_tests: [unique, not_null]
    - name: product_key
      data_tests:
        - not_null
        - relationships:
            arguments:
              to: ref('dim_products')
              field: product_key
```

**Data quality notes**

- `review_id` is **not unique** in the source data, so no uniqueness test is applied to it (a test would fail on real duplicates).
- Raw columns are loaded as text, and staging models use `try_cast` and `try_to_timestamp` so malformed values become `NULL` instead of breaking the build.

---

## Orchestration

Airflow runs the pipeline in Docker. **Astronomer Cosmos** reads the dbt project and turns it into Airflow tasks automatically: one task per model, each followed by its tests, with the same dependencies as the dbt graph.

```
load_raw  ──►  dbt task group (staging → marts → tests → snapshot)
```

### DAG graph

![Airflow graph view](olist_dbt/docs/images/Graph.png)

### Successful run

The latest full run finished with status **success** in about 20 minutes (`00:19:55`).

![Airflow run details](olist_dbt/docs/images/Details.png)

### Task events

Each dbt model and each test shows as its own task (`running` then `success`), including the customer snapshot.

![Airflow event log](olist_dbt/docs/images/Eventlog.png)

**Why Cosmos instead of a single `dbt build` task:** a failure points to the exact model or test, each model can be retried on its own, and the Airflow graph mirrors the dbt lineage.

> This setup uses Airflow's `standalone` mode with SQLite and the sequential executor, which is meant for local development. A production deployment would use PostgreSQL, a Celery or Kubernetes executor, and a managed or always-on service.

---

## Power BI Dashboard

![Olist executive dashboard](olist_dbt/docs/images/Dashboard.png)

Connected to the Snowflake `ANALYTICS.DBT_DEV_MARTS` star schema in **Import** mode through a dedicated read-only role (`BI_ROLE`). The executive report tracks sales performance, customer satisfaction and logistics efficiency across Brazil:

- **Executive KPIs:** 99K total orders, 13.59M BRL total revenue, 12.50 average delivery days and a 4.09 average review score.
- **Revenue trend:** line chart of `Total Revenue` by year (2016 to 2018).
- **Top product categories:** horizontal bar chart ranking categories by revenue (`dim_products[category_name_en]`).
- **Logistics and late deliveries:** column chart of `Late Delivery %` by customer state (`dim_customers[state]`), with higher delay rates in northern and northeastern states such as `AL` (24%) and `MA` (20%).
- **Interactive slicers:** filter the report by year (`dim_date[year]`) and order status (`fact_orders[order_status]`).

Example DAX measures:

```dax
Total Revenue = SUM(fact_order_items[price])

Orders = DISTINCTCOUNT(fact_orders[order_id])

Late Delivery % =
DIVIDE(
    CALCULATE(COUNTROWS(fact_orders), fact_orders[is_late] = TRUE()),
    CALCULATE(COUNTROWS(fact_orders), NOT ISBLANK(fact_orders[is_late]))
)
```

---

## Key Findings

Top categories by revenue (all order statuses, in BRL):

| Rank | Category | Items sold | Revenue |
|---|---|---|---|
| 1 | `health_beauty` | 9,670 | 1.26M |
| 2 | `watches_gifts` | 5,991 | 1.21M |
| 3 | `bed_bath_table` | 11,115 | 1.04M |
| 4 | `sports_leisure` | 8,641 | 0.99M |
| 5 | `computers_accessories` | 7,827 | 0.91M |

---

## Getting Started

### Prerequisites

- A Snowflake account
- Python 3.11 and Git
- Docker Desktop (for Airflow)
- Power BI Desktop (for the dashboard)
- The Olist CSV files from Kaggle in a `data/` folder

### 1. Set up Snowflake

Run `setup.sql` in a Snowsight worksheet:

```sql
use role accountadmin;

create warehouse if not exists DBT_WH
  warehouse_size = 'XSMALL' auto_suspend = 60 auto_resume = true;

create database if not exists RAW;
create database if not exists ANALYTICS;
create role if not exists DBT_ROLE;

grant usage on warehouse DBT_WH to role DBT_ROLE;
grant all on database RAW to role DBT_ROLE;
grant all on database ANALYTICS to role DBT_ROLE;
grant all on all schemas in database RAW to role DBT_ROLE;
grant all on future schemas in database RAW to role DBT_ROLE;
grant role DBT_ROLE to user <YOUR_USERNAME>;
```

### 2. Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure credentials

Environment variables (Windows CMD shown, use `export` on Linux or macOS):

```cmd
set SNOWFLAKE_ACCOUNT=<account_identifier>
set SNOWFLAKE_USER=<user>
set SNOWFLAKE_PASSWORD=<password>
```

Copy `profiles.yml.example` to `~/.dbt/profiles.yml`.

### 4. Load the raw data

```bash
python load_raw.py
```

### 5. Build the dbt project

```bash
cd olist_dbt
dbt build                          # models + tests
dbt snapshot                       # customer history
dbt docs generate && dbt docs serve
```

### 6. Run with Airflow (optional)

Create `airflow/.env` with the three `SNOWFLAKE_*` variables above (no quotes), then:

```bash
cd airflow
docker compose up --build
```

Open `http://localhost:8080`, switch on `olist_pipeline` and trigger it. The first start prints the admin password in the logs.

### 7. Connect Power BI

1. Open Power BI Desktop and choose **Get data → Snowflake**.
2. Use your account URL (`<account>.snowflakecomputing.com`) and warehouse `DBT_WH`, with role `BI_ROLE` in the advanced options.
3. Select the tables of `ANALYTICS.DBT_DEV_MARTS` in **Import** mode and recreate the relationships shown in [Data Model](#data-model).

---

## Roadmap

- [ ] GitHub Actions workflow running `dbt build` on every pull request
- [ ] Source freshness checks and alerting on failed tests
- [ ] Move Airflow to PostgreSQL with a parallel executor

---

## Author

**Hamza Ben Allou**, Master's student in Data Science and Analytics (Faculté Polydisciplinaire de Safi), focused on data engineering.
