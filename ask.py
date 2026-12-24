from generate_sql import generate_sql
from run_query import run_query

question = "Quelles sont les 5 stations avec le plus de départs ?"

sql = generate_sql(question)              # appelle generate_sql avec la question
print(sql)

columns, rows = run_query(sql)    # appelle run_query avec le SQL
print(columns)
for row in rows:
    print(row)