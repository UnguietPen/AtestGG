import sys
from PySide6.QtWidgets import (
    QApplication, QLabel, QMainWindow, QPushButton,
    QStackedWidget, QVBoxLayout, QWidget, QFileDialog,
    QHBoxLayout, QTableWidget, QTableWidgetItem, QSpinBox,
    QCheckBox, QMessageBox
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt
from pathlib import Path
from file_tools import question_counter_old


def open_file():
    path, _ = QFileDialog.getOpenFileName(None, "Choose a file", str(Path.home()),
                                          "Word file (*.docx);;Pdf files (*.pdf);;All files (*)")
    if path:
        return path
    else:
        return None

def open_files():
    paths, _ = QFileDialog.getOpenFileNames(None, "Choose files", str(Path.home()),
                                            "Word files (*.docx);;Pdf files (*.pdf);;All files (*)")
    if paths:
        return paths
    else:
        return None

def choose_save_location():
    save_path, _ = QFileDialog.getSaveFileName(None, "Save as", str(Path.home()),
                                            "Word file (*.docx);;Pdf file (*.pdf)")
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
        
        self.topics_question_numbers = []
        
        main = QHBoxLayout(self)    # The main layout that arranges the columns horizontally
        first_column = QVBoxLayout()
        main.addLayout(first_column)
        
        question_number = QHBoxLayout()
        question_number_label = QLabel("Total number of questions:")
        self.question_number_spin = QSpinBox()
        self.question_number_spin.setMinimum(1)
        self.question_number_spin.setValue(10)
        question_number.addWidget(question_number_label, 7)
        question_number.addWidget(self.question_number_spin, 3)
        first_column.addLayout(question_number)
        
        tables = QHBoxLayout()
        
        topics_table_layout = QVBoxLayout()
        topics_label = QLabel("Number of questions on each topic (leave -1 for a random amount for each test):", wordWrap=True)
        topics_table_layout.addWidget(topics_label)
        self.topics_table = QTableWidget(0, 3)
        self.topics_table.setHorizontalHeaderLabels(["Files", "Topic", "Amount"]) # To-do: finish the table
        topics_table_layout.addWidget(self.topics_table)
        self.topics_table.cellChanged.connect(self.topic_table_cell_edited)
        
        levels_table_layout = QVBoxLayout()
        levels_label = QLabel("Number of questions on each topic's level (leave -1 for a random amount for each test):", wordWrap=True)
        levels_table_layout.addWidget(levels_label)
        self.levels_table = QTableWidget(0, 5)
        self.levels_table.setHorizontalHeaderLabels(["topic", "1", "2", "3", "4"])
        levels_table_layout.addWidget(self.levels_table)
        
        tables.addLayout(topics_table_layout)
        tables.addLayout(levels_table_layout)
        first_column.addLayout(tables, 1)
        
        buttons = QVBoxLayout() # This layout is located inside the first column and contains the buttons to select files
        buttons.addStretch()
        open_header_files = QPushButton("Open header file")
        open_header_files.clicked.connect(self.open_header_file_button_action)
        buttons.addWidget(open_header_files)
        open_tests_files = QPushButton("Open test files")
        open_tests_files.clicked.connect(self.open_test_files_button_action)
        buttons.addWidget(open_tests_files)
        choose_save_location_button = QPushButton("Choose output file location")
        choose_save_location_button.clicked.connect(choose_save_location)
        buttons.addWidget(choose_save_location_button)
        first_column.addLayout(buttons, 3)
    
    def open_header_file_button_action(self):
        open_file()
    
    def open_test_files_button_action(self):
        files = open_files()
        if files is None:
            return
        self.topics_table.blockSignals(True)
        
        # Filling the self.topics_table
        topics = question_counter_old(files)
        self.topics_table.setRowCount(len(topics))
        for r, t in enumerate(topics):
            values = (str(topics[t]["total"]), t, "-1")
            self.topics_question_numbers.append(-1)
            for c, v in enumerate(values):
                item = QTableWidgetItem(v)
                if c != 2:
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.topics_table.setItem(r, c, item)
        self.topics_table.blockSignals(False)
        
    
    def topic_table_cell_edited(self, r, c):
        if c != 2:
            return
        item = self.topics_table.item(r, c)
        text = item.text().strip()
        if not text.isdigit() or int(text) < -1:
            self.topics_table.blockSignals(True)
            item.setText("-1")
            self.topics_table.blockSignals(False)
            return
        self.topics_question_numbers[r] = int(text)
        total = sum(self.topics_question_numbers)
        if total > self.question_number_spin.value():
            amount = total - self.question_number_spin.value()
            QMessageBox.warning(self, "Warning", f"Entered number of questions across all topics is greater than the entered total question amount! (by {amount})")
            self.topics_question_numbers[r] = -1
            self.topics_table.blockSignals(True)
            item.setText("-1")
            self.topics_table.blockSignals(False)
            return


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
