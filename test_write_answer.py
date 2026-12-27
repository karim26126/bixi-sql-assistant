from run_query import MAX_ROWS
from write_answer import build_content


def test_resultat_complet():
    assert "incomplet" not in build_content("Q", "SELECT 1", ["nb"], [(1,)])


def test_resultat_tronque_est_signale():
    rows = [(i,) for i in range(MAX_ROWS)]
    assert "Résultat incomplet" in build_content("Q", "SELECT 1", ["nb"], rows)
