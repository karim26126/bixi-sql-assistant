from datetime import date, datetime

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


def test_meme_journee_dans_deux_formats():
    assert same_result([(date(2025, 3, 1),)], [(datetime(2025, 3, 1),)]) is True


def test_nombre_de_decimales():
    assert same_result([(75.4,)], [(75,)], decimals=0) is True
    assert same_result([(75.4,)], [(75,)]) is False
