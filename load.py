import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

CSV_PATH = "data/trajets_2025.csv"
BLOCK_SIZE = 1024 * 1024  # 1 Mo

with psycopg.connect(
    host="127.0.0.1",
    port=5432,
    dbname="bixi",
    user="bixi",
    password=os.getenv("POSTGRES_PASSWORD"),
) as conn:
    with conn.cursor() as cur:
        cur.execute("TRUNCATE raw_trips")
        with open(CSV_PATH, "rb") as f:
            with cur.copy("COPY raw_trips FROM STDIN WITH (FORMAT csv, HEADER true)") as copy:
                while block := f.read(BLOCK_SIZE):
                    copy.write(block)
        cur.execute("SELECT COUNT(*) FROM raw_trips")
        print(f"Lignes importées : {cur.fetchone()[0]}")