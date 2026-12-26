from datetime import date, datetime
from decimal import Decimal
from itertools import permutations


def normalize(value, decimals: int = 1):
    """Rend deux valeurs équivalentes comparables (16.82 et Decimal('16.8') deviennent 16.8)."""
    if isinstance(value, (int, float, Decimal)):
        return round(float(value), decimals)
    if isinstance(value, datetime):  # une journée peut arriver sous forme de minuit
        return value.date().isoformat() if value.time() == datetime.min.time() else value
    if isinstance(value, date):
        return value.isoformat()
    return value


def same_result(expected: list[tuple], actual: list[tuple], decimals: int = 1) -> bool:
    """Vrai si toutes les valeurs attendues sont présentes, même avec des colonnes en plus."""
    if len(expected) != len(actual):
        return False
    if not expected:
        return True

    expected_rows = sorted(([normalize(v, decimals) for v in row] for row in expected), key=str)
    for columns in permutations(range(len(actual[0])), len(expected[0])):
        chosen_rows = sorted(([normalize(row[i], decimals) for i in columns] for row in actual), key=str)
        if chosen_rows == expected_rows:
            return True
    return False