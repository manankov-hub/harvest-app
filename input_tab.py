from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import (QWidget, QLabel, QComboBox, QSpinBox,
                             QDoubleSpinBox, QLineEdit, QPushButton,
                             QProgressBar, QFormLayout, QVBoxLayout,
                             QHBoxLayout, QMessageBox)

import database
import logic


class InputTab(QWidget):
    data_saved = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.combo_culture = QComboBox()
        self.combo_culture.addItems(logic.CULTURES)

        self.spin_year = QSpinBox()
        self.spin_year.setRange(1990, 2100)
        self.spin_year.setValue(2025)

        self.spin_area = QDoubleSpinBox()
        self.spin_area.setRange(0.01, 1000000)
        self.spin_area.setDecimals(2)
        self.spin_area.setSuffix(" га")

        self.spin_yield = QDoubleSpinBox()
        self.spin_yield.setRange(0.01, 1000000)
        self.spin_yield.setDecimals(2)
        self.spin_yield.setSuffix(" ц/га")

        self.spin_costs = QDoubleSpinBox()
        self.spin_costs.setRange(0, 100000000)
        self.spin_costs.setDecimals(2)
        self.spin_costs.setSuffix(" тыс. руб.")

        self.edit_waste = QLineEdit()
        self.edit_waste.setReadOnly(True)
        self.edit_waste.setPlaceholderText("—")

        self.edit_cost = QLineEdit()
        self.edit_cost.setReadOnly(True)
        self.edit_cost.setPlaceholderText("—")

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setFormat("Заполненность данных: %p%")

        btn_calc = QPushButton("Себестоимость 1 ц")
        btn_save = QPushButton("Сохранить в БД")

        form = QFormLayout()
        form.addRow("Тип культуры:", self.combo_culture)
        form.addRow("Год:", self.spin_year)
        form.addRow("Площадь посева:", self.spin_area)
        form.addRow("Урожайность:", self.spin_yield)
        form.addRow("Производственные затраты:", self.spin_costs)
        form.addRow("Процент отходов (справочник):", self.edit_waste)
        form.addRow("Себестоимость 1 ц:", self.edit_cost)

        buttons = QHBoxLayout()
        buttons.addWidget(btn_calc)
        buttons.addWidget(btn_save)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.progress)
        layout.addLayout(buttons)
        layout.addStretch()

        self.combo_culture.currentIndexChanged.connect(self.update_waste)
        self.combo_culture.currentIndexChanged.connect(self.update_fill)
        self.spin_year.valueChanged.connect(self.update_fill)
        self.spin_area.valueChanged.connect(self.update_fill)
        self.spin_yield.valueChanged.connect(self.update_fill)
        self.spin_costs.valueChanged.connect(self.update_fill)
        btn_calc.clicked.connect(self.calculate)
        btn_save.clicked.connect(self.save_record)

        self.update_waste()
        self.update_fill()

    def update_waste(self):
        """Процент отходов выводится из справочника в отдельное поле."""
        culture = self.combo_culture.currentText()
        self.edit_waste.setText("{:.0f} %".format(logic.get_waste_percent(culture)))

    def update_fill(self, *args):
        values = (self.combo_culture.currentText(), self.spin_year.value(),
                  self.spin_area.value(), self.spin_yield.value(),
                  self.spin_costs.value(), self.edit_waste.text(),
                  self.edit_cost.text())
        self.progress.setValue(logic.calc_filled_percent(values))

    def calculate(self):
        if self.spin_area.value() <= 0 or self.spin_yield.value() <= 0:
            QMessageBox.warning(self, "Ошибка",
                                "Площадь и урожайность должны быть больше нуля")
            return
        culture = self.combo_culture.currentText()
        waste = logic.get_waste_percent(culture)
        cost = logic.calc_cost_per_centre(self.spin_costs.value(),
                                          self.spin_area.value(),
                                          self.spin_yield.value(), waste)
        self.edit_cost.setText("{:.2f} руб./ц".format(cost))
        self.update_fill()

    def save_record(self):
        if not self.edit_cost.text():
            QMessageBox.warning(self, "Ошибка",
                                "Сначала рассчитайте себестоимость 1 ц")
            return
        session = database.Session()
        try:
            database.add_record(
                session,
                self.combo_culture.currentText(),
                self.spin_year.value(),
                self.spin_area.value(),
                self.spin_yield.value(),
                logic.get_waste_percent(self.combo_culture.currentText()),
                self.spin_costs.value(),
                float(self.edit_cost.text().split()[0]),
            )
        finally:
            session.close()
        self.data_saved.emit()
        QMessageBox.information(self, "Сохранено",
                                "Запись добавлена в базу данных")
