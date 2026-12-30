import sys

from PyQt5.QtWidgets import QApplication, QMainWindow, QTabWidget

import database
from input_tab import InputTab
from chart_tab import ChartTab


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Себестоимость продукции растениеводства")
        self.resize(760, 520)

        self.tabs = QTabWidget()
        self.input_tab = InputTab()
        self.chart_tab = ChartTab()
        self.tabs.addTab(self.input_tab, "Ввод данных")
        self.tabs.addTab(self.chart_tab, "Диаграмма")
        self.setCentralWidget(self.tabs)

        self.input_tab.data_saved.connect(self.chart_tab.refresh_filters)


def main():
    database.init_db()
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
