import logic


def test_get_waste_percent():
    assert logic.get_waste_percent("Овощи открытого грунта") == 10.0
    assert logic.get_waste_percent("Овощи закрытого грунта") == 5.0
    assert logic.get_waste_percent("Картофель") == 7.0
