import glob
import os

import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas

REQUIRED = ["SNOWFLAKE_ACCOUNT", "SNOWFLAKE_USER", "SNOWFLAKE_PASSWORD"]
missing = [v for v in REQUIRED if not os.getenv(v)]
if missing:
    raise SystemExit(f"Missing environment variables: {', '.join(missing)}")

conn = snowflake.connector.connect(
    account=os.environ["SNOWFLAKE_ACCOUNT"],
    user=os.environ["SNOWFLAKE_USER"],
    password=os.environ["SNOWFLAKE_PASSWORD"],
    role=os.getenv("SNOWFLAKE_ROLE", "DBT_ROLE"),
    warehouse=os.getenv("SNOWFLAKE_WAREHOUSE", "DBT_WH"),
    database="RAW",
)
cur = conn.cursor()
cur.execute("create schema if not exists RAW.OLIST")
cur.execute("use schema RAW.OLIST")

for path in sorted(glob.glob("data/*.csv")):
    name = os.path.basename(path).replace(".csv", "")
    table = name.replace("olist_", "").replace("_dataset", "").upper()

    # dtype=str: the raw layer keeps everything as text; dbt will cast types later
    df = pd.read_csv(path, dtype=str)
    df.columns = [c.upper() for c in df.columns]

    ok, _, nrows, _ = write_pandas(
        conn, df, table, schema="OLIST", database="RAW",
        auto_create_table=True, overwrite=True,
    )
    print(f"{table}: {nrows} rows loaded (success={ok})")

conn.close()