import sys
from PySide6.QtWidgets import (
    QApplication, QLabel, QMainWindow, QPushButton,
    QVBoxLayout, QWidget, QFileDialog,
    QHBoxLayout, QTableWidget, QTableWidgetItem, QSpinBox,
    QTabWidget, QStyledItemDelegate
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt
from pathlib import Path
from file_tools import question_counter_old
from i18n import setup, _


def non_negative(l):
    return [x for x in l if x >= 0]


class IntDelegate(QStyledItemDelegate):
    def __init__(self, screen, parent = None):
        super().__init__(parent)
        self.screen = screen
    
    def createEditor(self, parent, option, index):
        spin = QSpinBox(parent)
        topics = self.screen.topics
        topic_names = list(topics)
        levels = self.screen.levels
        level_names = list(levels)
        row, col = index.row(), index.column()
        
        if row == 0 and col == 0:
            minimum = 1
            maximum = sum(topics[t]["total"] for t in topics)
        elif row == 0:
            minimum = -1
            level = level_names[col - 1]
            maximum = sum(topics[t].get(level, 0) for t in topics)
        elif col == 0:
            minimum = -1
            maximum = topics[topic_names[row - 1]]["total"]
        else:
            minimum = -1
            maximum = topics[topic_names[row - 1]].get(level_names[col - 1], 0)
        
        spin.setRange(minimum, maximum)
        spin.setFrame(False)
        return spin
    
    def setEditorData(self, editor, index):
        try:
            editor.setValue(int(index.data()))
        except (TypeError, ValueError):
            editor.setValue(0)
    
    def setModelData(self, editor, model, index):
        editor.interpretText()
        model.setData(index, str(editor.value()))


class GenerateScreen(QWidget):
    def __init__(self):
        super().__init__()
        
        self.topics = {}
        self.levels = {}
        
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
        
        opened_files_layout = QVBoxLayout()
        uploaded_files_label = QLabel(_("Uploaded files:"), wordWrap=True)
        opened_files_layout.addWidget(uploaded_files_label)
        self.opened_files_table = QTableWidget(0, 2)
        self.opened_files_table.setHorizontalHeaderLabels([_("Topic"), _("Total"), ]) # To-do: finish the table
        opened_files_layout.addWidget(self.opened_files_table)
        
        questions_layout = QVBoxLayout()
        self.questions_table_label = QLabel(_("Number of questions of each level (leave -1 for a random amount for each test):"), wordWrap=True)
        questions_layout.addWidget(self.questions_table_label)
        
        self.questions_table = QTableWidget(1, 1)
        self.questions_table.setHorizontalHeaderLabels(["All levels"])
        self.questions_table.setVerticalHeaderLabels(["All topics"])
        questions_layout.addWidget(self.questions_table)
        
        tables.addLayout(opened_files_layout)
        tables.addLayout(questions_layout)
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
        
        self.topics, self.levels = question_counter_old(files)
        
        # Filling the headers in both tables
        self.opened_files_table.setColumnCount(2 + len(self.levels))
        self.questions_table.setColumnCount(1 + len(self.levels))
        for c, l in enumerate(self.levels):
            self.opened_files_table.setHorizontalHeaderItem(c + 2, QTableWidgetItem(str(l)))
            self.questions_table.setHorizontalHeaderItem(c+1, QTableWidgetItem(str(l)))
        
        # Filling the self.opened_files_table
        self.opened_files_table.blockSignals(True)
        self.opened_files_table.setRowCount(len(self.topics))
        for r, t in enumerate(self.topics):
            for c, v in enumerate((t, str(self.topics[t]["total"]))):
                item = QTableWidgetItem(v)
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.opened_files_table.setItem(r, c, item)
            for c, l in enumerate(self.levels):
                if l not in self.topics[t]:
                    value = 0
                else:
                    value = self.topics[t][l]
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.opened_files_table.setItem(r, c + 2, item)
        self.opened_files_table.blockSignals(False)
        
        # Filling the self.questions_table
        self.questions_table.blockSignals(True)
        self.questions_table.setRowCount(len(self.topics) + 1)
        for r, t in enumerate(self.topics):
            vheader = QTableWidgetItem(t)
            self.questions_table.setVerticalHeaderItem(r + 1, vheader)
            item = QTableWidgetItem()
            item.setToolTip(str(self.topics[t]["total"]))
            self.questions_table.setItem(r + 1, 0, item)
            for c, l in enumerate(self.levels):
                if l in self.topics[t]:
                    item = QTableWidgetItem()
                    item.setToolTip(str(self.topics[t][l]))
                    self.questions_table.setItem(r + 1, c + 1, item)
                else:
                    item = QTableWidgetItem("0")
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    item.setToolTip("No files with both this topic and this level opened")
                    self.questions_table.setItem(r + 1, c + 1, item)
        self.questions_table.setItemDelegate(IntDelegate(self, self.questions_table))
        self.questions_table.blockSignals(False)
                
    
    def choose_tests_save_folder_action(self):
        folder, i = QFileDialog.getSaveFileName(None, _("Save as"), str(Path.home()),
                                                   "Word file (*.docx);;Pdf file (*.pdf)")
        if not folder:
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
        
        choose_tests_save_folder = QAction(_("Choose tests save folder..."), self)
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
