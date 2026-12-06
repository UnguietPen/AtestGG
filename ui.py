import sys
from PySide6.QtWidgets import (
    QApplication, QLabel, QMainWindow, QPushButton,
    QStackedWidget, QVBoxLayout, QWidget, QFileDialog, QHBoxLayout
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt
from pathlib import Path


def open_file():
    path, _ = QFileDialog.getOpenFileName(None, "Choose a file", str(Path.home()),
                                          "Word file (*.docx);;Pdf files (*.pdf);;All files (*)")
    if path:
        return path
    else:
        return None

def open_files():
    paths, _ = QFileDialog.getOpenFileNames(None, "Choose files", str(Path.home()),
                                            "Word file (*.docx);;Pdf files (*.pdf);;All files (*)")
    if paths:
        return paths
    else:
        return None

def choose_save_location():
    save_path, _ = QFileDialog.getSaveFileName(None, "Save as", str(Path.home()),
                                            "Word file (*.docx);;Pdf files (*.pdf)")
    if save_path:
        return save_path
    else:
        return None


class HomeScreen(QWidget):
    def __init__(self, go_to_settings, go_to_generate_screen):
        super().__init__()
        layout = QVBoxLayout(self)
        
        label = QLabel("Welcome to AtestGG!")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        
        generate_screen_button = QPushButton("Generate tests")
        generate_screen_button.clicked.connect(go_to_generate_screen)
        layout.addWidget(generate_screen_button)
        
        settings_button = QPushButton("Settings")
        settings_button.clicked.connect(go_to_settings)
        layout.addWidget(settings_button)


class GenerateScreen(QWidget):
    def __init__(self):
        super().__init__()
        main = QHBoxLayout(self)
        first_column = QVBoxLayout()
        main.addLayout(first_column)
        
        label = QLabel("Generate tests")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        first_column.addStretch()
        first_column.addWidget(label)
        
        buttons = QVBoxLayout()
        buttons.addStretch()
        open_header_files = QPushButton("Open header file")
        open_header_files.clicked.connect(open_file)
        buttons.addWidget(open_header_files)
        open_tests_files = QPushButton("Open tests files")
        open_tests_files.clicked.connect(open_files)
        buttons.addWidget(open_tests_files)
        buttons.addWidget(QPushButton("Choose output file location"))
        first_column.addLayout(buttons)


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
        self.resize(1000, 750)

        self.stack = QStackedWidget()
        self.home = HomeScreen(self.show_settings, self.show_generate_screen)
        self.settings = SettingsScreen(self.show_home)
        self.generate_screen = GenerateScreen()

        self.stack.addWidget(self.home)
        self.stack.addWidget(self.settings)
        self.stack.addWidget(self.generate_screen)
        self.setCentralWidget(self.stack)

        self.create_menus()

    def show_home(self):
        self.stack.setCurrentWidget(self.home)

    def show_settings(self):
        self.stack.setCurrentWidget(self.settings)
        
    def show_generate_screen(self):
        self.stack.setCurrentWidget(self.generate_screen)

    def create_menus(self):
        file_menu = self.menuBar().addMenu("&File")
        
        select_folder_action = QAction("&Select folder", self)
        file_menu.addAction(select_folder_action)
        
        view_menu = self.menuBar().addMenu("&View")
        
        home_action = QAction("&Home", self)
        home_action.triggered.connect(self.show_home)
        view_menu.addAction(home_action)
        
        generate_tests_action = QAction("&Generate tests", self)
        generate_tests_action.triggered.connect(self.show_generate_screen)
        view_menu.addAction(generate_tests_action)
        
        grade_tests_action = QAction("&Grade tests", self)
        # grade_tests_action.triggered.connect()
        view_menu.addAction(grade_tests_action)
        
        settings_action = QAction("&Settings", self)
        settings_action.triggered.connect(self.show_settings)
        view_menu.addAction(settings_action)
        
        app_credits_action = QAction("&Credits", self)
        # app_credits_action.triggered.connect()
        view_menu.addAction(app_credits_action)
        

def run():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
