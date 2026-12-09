import glob
import os

import pandas as pd
import snowflake.connector 
from snowflake.connector.pandas_tools import write_pandas

ACCOUNT = "PSRCWYD-EN79552"
USER = "HAMZABENALLOU382@GMAIL.COM"
PASSWORD = os.getenv("SNOWFLAKE_PASSWORD", "Hamza!@#123")
ROLE = "DBT_ROLE"
WAREHOUSE = "DBT_WH"
DATABASE = "ANALYTICS"

conn = snowflake.connector.connect(
    account=ACCOUNT,
    user=USER,
    password=PASSWORD,
    role=ROLE,
    warehouse=WAREHOUSE,
    database=DATABASE,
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