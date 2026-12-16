import sys
from PySide6.QtWidgets import (
    QApplication, QLabel, QMainWindow, QPushButton,
    QStackedWidget, QVBoxLayout, QWidget, QFileDialog,
    QHBoxLayout, QTableWidget, QTableWidgetItem, QSpinBox,
    QCheckBox, QRadioButton, QMessageBox, QButtonGroup,
    QTabWidget
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt
from pathlib import Path
from file_tools import question_counter_old
from i18n import setup, _


def non_negative(l):
    return [x for x in l if x >= 0]


class GenerateScreen(QWidget):
    def __init__(self):
        super().__init__()
        
        self.topics_question_amounts = []
        self.levels_total_questions_amounts = []
        self.levels_per_topic_question_amounts = []
        
        main_layout = QVBoxLayout(self)
        
        question_number = QHBoxLayout()
        question_number_label = QLabel(_("Total number of questions:"))
        self.question_number_spin = QSpinBox()
        self.question_number_spin.setMinimum(1)
        self.question_number_spin.setValue(10)
        question_number.addWidget(question_number_label, 7)
        question_number.addWidget(self.question_number_spin, 3)
        main_layout.addLayout(question_number)
        
        tables = QHBoxLayout()
        
        uploaded_files_layout = QVBoxLayout()
        uploaded_files_label = QLabel(_("Uploaded files:"), wordWrap=True)
        uploaded_files_layout.addWidget(uploaded_files_label)
        self.uploaded_files_table = QTableWidget(0, 2)
        self.uploaded_files_table.setHorizontalHeaderLabels([_("Topic"), _("Total"),]) # To-do: finish the table
        uploaded_files_layout.addWidget(self.uploaded_files_table)
        self.uploaded_files_table.cellChanged.connect(self.topic_table_cell_edited)
        
        levels_tables_layout = QVBoxLayout()
        self.levels_label = QLabel(_("Number of questions of each level (leave -1 for a random amount for each test):"), wordWrap=True)
        levels_tables_layout.addWidget(self.levels_label)
        
        levels_tables_stack = QStackedWidget()
        
        self.levels_table_total = QTableWidget(0, 3)
        self.levels_table_total.setHorizontalHeaderLabels(["1", "2", "3"])
        
        self.levels_table_per_topic = QTableWidget(0, 4)
        self.levels_table_per_topic.setHorizontalHeaderLabels([_("Topic"), "1", "2", "3"])
        
        levels_tables_stack.addWidget(self.levels_table_total)
        levels_tables_stack.addWidget(self.levels_table_per_topic)
        levels_tables_layout.addWidget(levels_tables_stack)
        
        radio_layout = QHBoxLayout()
        
        radio_a = QRadioButton(_("Total"))
        radio_b = QRadioButton(_("Per topic"))
        radio_a.setChecked(True)
        radio_group = QButtonGroup(self)
        radio_group.addButton(radio_a, 0)
        radio_group.addButton(radio_b, 1)
        radio_group.idClicked.connect(levels_tables_stack.setCurrentIndex)
        
        radio_layout.addWidget(radio_a)
        radio_layout.addWidget(radio_b)
        radio_layout.addStretch()
        levels_tables_layout.addLayout(radio_layout)
        
        tables.addLayout(uploaded_files_layout)
        tables.addLayout(levels_tables_layout)
        main_layout.addLayout(tables)
        
        generate_tests_button = QPushButton(_("Generate tests"))
        generate_tests_button.clicked.connect(self.generate_tests_button_action)
        main_layout.addWidget(generate_tests_button)
    
    def open_header_file_action(self):
        file, i = QFileDialog.getOpenFileName(None, _("Open a file"), str(Path.home()),
                                              "Word file (*.docx);;Pdf files (*.pdf);;All files (*)")
        if not file:
            return
    
    def open_test_files_action(self):
        files, i = QFileDialog.getOpenFileNames(None, _("Open files"), str(Path.home()),
                                                "Word files (*.docx);;Pdf files (*.pdf);;All files (*)")
        if not files:
            return
        
        topics, levels = question_counter_old(files)
        
        # Filling the self.uploaded_files_table
        self.uploaded_files_table.blockSignals(True)
        self.uploaded_files_table.setRowCount(len(topics))
        self.uploaded_files_table.setColumnCount(2+len(levels))
        for c, l in enumerate(levels):
            self.uploaded_files_table.setHorizontalHeaderItem(c+2, QTableWidgetItem(l))
        for r, t in enumerate(topics):
            for c, v in enumerate((t, str(topics[t]["total"]))):
                item = QTableWidgetItem(v)
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.uploaded_files_table.setItem(r, c, item)
            for c, l in enumerate(topics[t]):
                if l == "total":
                    continue
                value = self.uploaded_files_table.horizontalHeaderItem(c + 1).text()
                if value not in topics[t]:
                    value = 0
                item = QTableWidgetItem(str(topics[t][value]))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.uploaded_files_table.setItem(r, c + 1, item)
        self.uploaded_files_table.blockSignals(False)
        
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
    
    def choose_tests_save_folder_action(self):
        folder, i = QFileDialog.getSaveFileName(None, _("Save as"), str(Path.home()),
                                                   "Word file (*.docx);;Pdf file (*.pdf)")
        if not folder:
            return

    def topic_table_cell_edited(self, r, c):
        if c != 2:
            return
        item = self.uploaded_files_table.item(r, c)
        text = item.text().strip()
        if not text.isdigit() or int(text) < -1:
            self.uploaded_files_table.blockSignals(True)
            item.setText("-1")
            self.uploaded_files_table.blockSignals(False)
            return
        self.topics_question_amounts[r] = int(text)
        total = sum(non_negative(self.topics_question_amounts))
        if total > self.question_number_spin.value():
            amount = total - self.question_number_spin.value()
            QMessageBox.warning(self, _("Warning"), _("Entered number of questions across all topics is greater than the entered total question amount! (by") + str(amount) + ")")
            self.topics_question_amounts[r] = -1
            self.uploaded_files_table.blockSignals(True)
            item.setText("-1")
            self.uploaded_files_table.blockSignals(False)
            return
    
    def generate_tests_button_action(self):
        pass


class GradeScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        placeholder = QLabel("Grade tests")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(placeholder)


class SettingsScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        
        label = QLabel(_("Settings"))
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AtestGG")
        self.resize(1000, 750)
        
        self.tabs = QTabWidget()
        self.generate_screen = GenerateScreen()
        self.grade_screen = GradeScreen()
        self.settings = SettingsScreen()
        
        self.tabs.addTab(self.generate_screen, _("Generate tests"))
        self.tabs.addTab(self.grade_screen, _("Grade tests"))
        self.tabs.addTab(self.settings, _("Settings"))
        self.setCentralWidget(self.tabs)
        
        self.screens_file_actions = {}
        self.create_menus()
        self.tabs.currentChanged.connect(self.update_menus)

    def create_menus(self):
        bar = self.menuBar()
        file_menu = bar.addMenu(_("&File"))
        
        open_header_file = QAction(_("Open header file..."), self)
        open_header_file.triggered.connect(self.generate_screen.open_header_file_action)
        file_menu.addAction(open_header_file)
        
        open_test_files = QAction(_("Open test files..."), self)
        open_test_files.triggered.connect(self.generate_screen.open_test_files_action)
        file_menu.addAction(open_test_files)
        
        choose_tests_save_folder = QAction(_("Choose tests save folder..."))
        choose_tests_save_folder.triggered.connect(self.generate_screen.choose_tests_save_folder_action)
        file_menu.addAction(choose_tests_save_folder)
        
        quit_action = QAction(_("&Quit"), self)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)
        
        self.screens_file_actions = {self.generate_screen: [open_header_file, open_test_files, choose_tests_save_folder]}
    
    def update_menus(self, index):
        pass


def run():
    setup()
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
