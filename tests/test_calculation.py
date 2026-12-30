import logic


def test_calc_cost_per_centre():
    cost = logic.calc_cost_per_centre(
        costs=32400,   # тыс. руб.
        area=120,      # га
        yield_c=250,   # ц/га
        waste=10,      # %
    )
    assert round(cost, 2) == 1200.00
