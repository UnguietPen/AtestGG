import sys
from PySide6.QtWidgets import (
    QApplication, QLabel, QMainWindow, QPushButton,
    QStackedWidget, QVBoxLayout, QWidget
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt


class HomeScreen(QWidget):
    def __init__(self, go_to_settings):
        super().__init__()
        layout = QVBoxLayout(self)

        label = QLabel("Cool app")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)

        button = QPushButton("Settings")
        button.clicked.connect(go_to_settings)
        layout.addWidget(button)


class SettingsScreen(QWidget):
    def __init__(self, go_to_home):
        super().__init__()
        layout = QVBoxLayout(self)

        label = QLabel("Settings")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)

        button = QPushButton("Go to home")
        button.clicked.connect(go_to_home)
        layout.addWidget(button)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AtestGG")
        self.resize(500, 500)

        self.stack = QStackedWidget()
        self.home = HomeScreen(self.show_settings)
        self.settings = SettingsScreen(self.show_home)

        self.stack.addWidget(self.home)
        self.stack.addWidget(self.settings)
        self.setCentralWidget(self.stack)

        self.create_menus()

    def show_home(self):
        self.stack.setCurrentWidget(self.home)

    def show_settings(self):
        self.stack.setCurrentWidget(self.settings)

    def create_menus(self):
        file_menu = self.menuBar().addMenu("&File")

        select_folder_action = QAction("&Select folder", self)
        file_menu.addAction(select_folder_action)

        view_menu = self.menuBar().addMenu("&View")

        home_action = QAction("&Home", self)
        home_action.triggered.connect(self.show_home)
        view_menu.addAction(home_action)

        settings_action = QAction("&Settings", self)
        settings_action.triggered.connect(self.show_settings)
        view_menu.addAction(settings_action)

def run():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
