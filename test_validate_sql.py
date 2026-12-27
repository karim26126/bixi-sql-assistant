import pytest

from validate_sql import UnsafeSQL, validate_sql


def test_requete_normale_acceptee():
    validate_sql("SELECT COUNT(*) FROM trips")


@pytest.mark.parametrize(
    "attaque",
    [
        "DELETE FROM trips",
        "SELECT 1; DELETE FROM trips",
        "SELECT * FROM raw_trips",
        "SELECT set_config('statement_timeout', '0', false)",
    ],
)
def test_attaque_bloquee(attaque):
    with pytest.raises(UnsafeSQL):
        validate_sql(attaque)