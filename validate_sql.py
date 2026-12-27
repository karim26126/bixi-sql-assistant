import sqlglot
from sqlglot import exp

ALLOWED_TABLES = {"trips", "stations"}
FORBIDDEN_FUNCTIONS = {"set_config", "current_setting"}


class UnsafeSQL(Exception):
    """Le SQL généré ne respecte pas nos règles : on refuse de l'exécuter."""


def validate_sql(sql: str) -> None:
    """Lève UnsafeSQL si le SQL n'est pas une seule lecture de trips et stations."""
    try:
        statements = sqlglot.parse(sql, read="postgres")
    except sqlglot.errors.SqlglotError as exc:
        raise UnsafeSQL("SQL illisible") from exc

    if len(statements) != 1 or not isinstance(statements[0], exp.Query):
        raise UnsafeSQL("Une seule requête SELECT est permise")
    tree = statements[0]

    if tree.find(exp.Insert, exp.Update, exp.Delete, exp.Into, exp.Lock):
        raise UnsafeSQL("La requête ne doit rien modifier")

    # Les tables temporaires créées par la requête elle-même (WITH x AS ...) sont permises.
    allowed = ALLOWED_TABLES | {cte.alias.lower() for cte in tree.find_all(exp.CTE)}
    for table in tree.find_all(exp.Table):
        if table.db or table.name.lower() not in allowed:
            raise UnsafeSQL(f"Table interdite : {table.sql()}")

    for function in tree.find_all(exp.Anonymous):
        name = function.name.lower()
        if name.startswith("pg_") or name in FORBIDDEN_FUNCTIONS:
            raise UnsafeSQL(f"Fonction interdite : {name}")