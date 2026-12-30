from PyQt5.QtCore import Qt
from PyQt5.QtGui import QCursor
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QComboBox,
                             QPushButton, QLabel)

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

import database
import logic


class ChartTab(QWidget):
    def __init__(self):
        super().__init__()
        self.combo_culture = QComboBox()
        self.combo_year = QComboBox()
        btn_plot = QPushButton("Структура цены")

        filters = QHBoxLayout()
        filters.addWidget(QLabel("Культура:"))
        filters.addWidget(self.combo_culture)
        filters.addWidget(QLabel("Год:"))
        filters.addWidget(self.combo_year)
        filters.addWidget(btn_plot)
        filters.addStretch()

        self.figure = Figure(figsize=(6, 4))
        self.canvas = FigureCanvas(self.figure)

        layout = QVBoxLayout(self)
        layout.addLayout(filters)
        layout.addWidget(self.canvas)

        btn_plot.clicked.connect(self.plot_chart)
        self.canvas.mpl_connect("button_press_event", self.on_click)
        self.canvas.mpl_connect("motion_notify_event", self.on_motion)

        self.refresh_filters()

    def refresh_filters(self):
        """Перезаполняет фильтры культурами и годами из БД."""
        session = database.Session()
        try:
            records = session.query(database.Record).all()
        finally:
            session.close()
        cultures = sorted({r.culture for r in records})
        years = sorted({r.year for r in records})

        for combo, items in ((self.combo_culture, cultures),
                             (self.combo_year, years)):
            current = combo.currentText()
            combo.blockSignals(True)
            combo.clear()
            combo.addItem("(Все)")
            combo.addItems([str(i) for i in items])
            if current:
                index = combo.findText(current)
                if index >= 0:
                    combo.setCurrentIndex(index)
            combo.blockSignals(False)

    def get_filtered_records(self):
        session = database.Session()
        try:
            culture = self.combo_culture.currentText()
            year = self.combo_year.currentText()
            return database.get_records(
                session,
                None if culture == "(Все)" else culture,
                None if year == "(Все)" else int(year),
            )
        finally:
            session.close()

    def plot_chart(self):
        records = self.get_filtered_records()
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        self.bars = []
        self.bar_data = []

        if not records:
            ax.text(0.5, 0.5, "Нет данных", ha="center", va="center",
                    transform=ax.transAxes)
            self.canvas.draw_idle()
            return

        xs = range(len(records))
        width = 0.35
        fact_bars = ax.bar([x - width / 2 for x in xs],
                           [r.cost_per_cent for r in records],
                           width, label="Факт", color="#2e7d32")
        plan_bars = ax.bar([x + width / 2 for x in xs],
                           [logic.PLAN_COST] * len(records),
                           width, label="План", color="#9e9e9e")
        for x, r in zip(xs, records):
            self.bar_data.append((r.culture, r.year, r.cost_per_cent))
        self.bars = list(fact_bars) + list(plan_bars)

        ax.set_xticks(list(xs))
        ax.set_xticklabels(["{}, {} г.".format(r.culture, r.year)
                            for r in records], rotation=15, ha="right")
        ax.set_ylabel("Себестоимость, руб./ц")
        ax.set_title("Факт vs план")
        ax.legend()
        self.figure.tight_layout()
        self.canvas.draw_idle()

    def _hit_test(self, event):
        """Возвращает данные записи, если клик попал по столбцу."""
        for bar, data in zip(self.bars, self.bar_data):
            if bar.get_x() <= event.xdata <= bar.get_x() + bar.get_width():
                if 0 <= event.ydata <= bar.get_height():
                    return data
        return None

    def on_click(self, event):
        """Событие: клик по столбцу — данные записи в заголовок окна."""
        if event.xdata is None or event.ydata is None:
            return
        data = self._hit_test(event)
        if data is None:
            return

        class _Snapshot:
            pass

        snap = _Snapshot()
        snap.culture, snap.year, snap.cost_per_cent = data
        self.window().setWindowTitle(logic.format_record_title(snap))

    def on_motion(self, event):
        """Событие: наведение на столбец меняет курсор на «руку»."""
        if event.xdata is None or event.ydata is None or not self.bars:
            self.canvas.setCursor(QCursor(Qt.ArrowCursor))
            return
        over = any(bar.get_x() <= event.xdata <= bar.get_x() + bar.get_width()
                   and 0 <= event.ydata <= bar.get_height()
                   for bar in self.bars)
        self.canvas.setCursor(QCursor(Qt.PointingHandCursor if over
                                      else Qt.ArrowCursor))
