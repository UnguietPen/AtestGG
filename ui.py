import sys
from PySide6.QtWidgets import (
    QApplication, QLabel, QMainWindow, QPushButton,
    QStackedWidget, QVBoxLayout, QWidget, QFileDialog,
    QHBoxLayout, QTableWidget, QTableWidgetItem, QSpinBox,
    QCheckBox, QRadioButton, QMessageBox, QButtonGroup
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

def non_negative(l):
    return [x for x in l if x >= 0]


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
        
        self.topics_question_amounts = []
        self.levels_total_questions_amounts = []
        self.levels_per_topic_question_amounts = []
        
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
        
        levels_tables_layout = QVBoxLayout()
        self.levels_label = QLabel("Number of questions of each level (leave -1 for a random amount for each test):", wordWrap=True)
        levels_tables_layout.addWidget(self.levels_label)
        
        levels_tables_stack = QStackedWidget()
        
        self.levels_table_total = QTableWidget(0, 3)
        self.levels_table_total.setHorizontalHeaderLabels(["1", "2", "3"])
        
        self.levels_table_per_topic = QTableWidget(0, 4)
        self.levels_table_per_topic.setHorizontalHeaderLabels(["Topic", "1", "2", "3"])
        
        levels_tables_stack.addWidget(self.levels_table_total)
        levels_tables_stack.addWidget(self.levels_table_per_topic)
        levels_tables_layout.addWidget(levels_tables_stack)
        
        radio_layout = QHBoxLayout()
        
        radio_a = QRadioButton("Total")
        radio_b = QRadioButton("Per topic")
        radio_a.setChecked(True)
        radio_group = QButtonGroup(self)
        radio_group.addButton(radio_a, 0)
        radio_group.addButton(radio_b, 1)
        radio_group.idClicked.connect(levels_tables_stack.setCurrentIndex)
        
        radio_layout.addWidget(radio_a)
        radio_layout.addWidget(radio_b)
        radio_layout.addStretch()
        levels_tables_layout.addLayout(radio_layout)
        
        tables.addLayout(topics_table_layout)
        tables.addLayout(levels_tables_layout)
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
        topics, levels = question_counter_old(files)
        
        # Filling the self.topics_table
        self.topics_table.blockSignals(True)
        self.topics_table.setRowCount(len(topics))
        for r, t in enumerate(topics):
            values = (str(topics[t]["total"]), t, "-1")
            self.topics_question_amounts.append(-1)
            for c, v in enumerate(values):
                item = QTableWidgetItem(v)
                if c != 2:
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.topics_table.setItem(r, c, item)
        self.topics_table.blockSignals(False)
        
        # Filling the self.levels_table_total
        self.levels_table_total.blockSignals(True)
        self.levels_table_total.setRowCount(1)
        self.levels_table_total.setColumnCount(len(levels))
        for c, l in enumerate(levels):
            label = QTableWidgetItem(l)
            self.levels_table_total.setHorizontalHeaderItem(c, label)
            item = QTableWidgetItem("-1")
            item.setToolTip(str(levels[l]))
            self.levels_table_total.setItem(0, c, item)
        self.levels_table_total.blockSignals(False)
        
        # Filling the self.levels_table_per_topic
        self.levels_table_per_topic.blockSignals(True)
        self.levels_table_per_topic.setRowCount(len(topics))
        self.levels_table_per_topic.setColumnCount(len(levels) + 1)
        for c, l in enumerate(levels):
            label = QTableWidgetItem(l)
            self.levels_table_per_topic.setHorizontalHeaderItem(c + 1, label)
        for r, t in enumerate(topics):
            item = QTableWidgetItem(t)
            self.levels_table_per_topic.setItem(r, 0, item)
            for c in range(1, len(levels) + 1):
                item = QTableWidgetItem("-1")
                item.setToolTip(str(topics[t][self.levels_table_per_topic.horizontalHeaderItem(c).text()]))
                self.levels_table_per_topic.setItem(r, c, item)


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
        self.topics_question_amounts[r] = int(text)
        total = sum(non_negative(self.topics_question_amounts))
        if total > self.question_number_spin.value():
            amount = total - self.question_number_spin.value()
            QMessageBox.warning(self, "Warning", f"Entered number of questions across all topics is greater than the entered total question amount! (by {amount})")
            self.topics_question_amounts[r] = -1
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
