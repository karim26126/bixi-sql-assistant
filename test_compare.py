from evals.compare import same_result


def test_colonne_en_plus():
    expected = [("Berri", 10), ("Laurier", 5)]
    actual = [(1, "Berri", 10), (2, "Laurier", 5)]
    assert same_result(expected, actual) is True

def test_lignes_manquantes():
    expected = [("Berri", 10), ("Laurier", 5)]
    actual = [("Berri", 10)]
    assert same_result(expected, actual) is False

def test_mauvais_nombre():
    expected = [("Berri", 5)]
    actual = [("Berri", 10)]
    assert same_result(expected, actual) is False

def test_ordre_different():
    expected = [("Berri", 10), ("Laurier", 5)]
    actual = [("Laurier", 5), ("Berri", 10)]
    assert same_result(expected, actual) is True