import logic


class FakeRecord:
    culture = "Картофель"
    year = 2025
    cost_per_cent = 1000.0


def test_click_event_title():
    title = logic.format_record_title(FakeRecord())
    assert title == "Картофель, 2025 г.: факт 1000 руб./ц, план 1200 руб./ц"
