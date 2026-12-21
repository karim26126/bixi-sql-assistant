from top_stations import mois_du_trajet

def test_trajet_en_juillet():
    # 1751400000000 ms = 1er juillet 2025, vers 16 h à Montréal
    assert mois_du_trajet("1751400000000") == 7


def test_date_invalide():
    assert mois_du_trajet("abc") is None


def test_trajet_en_aout():
    # 1754078400000 ms = juillet + 31 jours = 1er août 2025, vers 16 h à Montréal
    assert mois_du_trajet("1754078400000") == 8