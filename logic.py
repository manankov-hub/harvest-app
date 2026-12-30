PLAN_COST = 1200.0  # плановая себестоимость, руб./ц

CULTURES = [
    "Овощи открытого грунта",
    "Овощи закрытого грунта",
    "Картофель",
]

# Справочник: процент отходов по культурам
WASTE_PERCENTS = {
    "Овощи открытого грунта": 10.0,
    "Овощи закрытого грунта": 5.0,
    "Картофель": 7.0,
}


def get_waste_percent(culture):
    """Возвращает процент отходов из справочника для выбранной культуры."""
    return WASTE_PERCENTS.get(culture, 0.0)


def calc_cost_per_centre(costs, area, yield_c, waste):
    """Себестоимость 1 ц продукции растениеводства с учётом отходов.

    costs   — производственные затраты, тыс. руб.
    area    — площадь посева, га
    yield_c — урожайность, ц/га
    waste   — процент отходов, %
    Возврат: себестоимость 1 ц, руб.
    """
    gross = yield_c * area * (1 - waste / 100)
    if gross <= 0:
        raise ValueError("Урожайность и площадь должны быть больше нуля")
    return costs * 1000 / gross


def calc_filled_percent(values):
    """Заполненность данных: доля непустых полей формы, % (0..100)."""
    filled = sum(1 for v in values if v is not None and str(v).strip() != "")
    return round(filled / len(values) * 100)


def format_record_title(record):
    """Заголовок окна при клике по точке/столбцу диаграммы."""
    return ("{}, {} г.: факт {:.0f} руб./ц, план {:.0f} руб./ц".format(
        record.culture, record.year, record.cost_per_cent, PLAN_COST))
