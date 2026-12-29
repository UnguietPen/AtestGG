import sys
from PySide6.QtWidgets import (
    QApplication, QLabel, QMainWindow, QPushButton,
    QVBoxLayout, QWidget, QFileDialog,
    QHBoxLayout, QTableWidget, QTableWidgetItem, QSpinBox,
    QTabWidget, QStyledItemDelegate, QSizePolicy,
    QMessageBox
)
from PySide6.QtGui import QAction, QPixmap
from PySide6.QtCore import Qt
from pathlib import Path
from file_tools import question_counter_old
from i18n import setup, _


def non_negative(l):
    return [x for x in l if x >= 0]


class ImageLabel(QLabel):
    def __init__(self):
        super().__init__()
        self.pmap = None # Pixmap
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.setMinimumSize(100, 100)
        
    def load(self, path):
        pixmap = QPixmap(str(path))
        if pixmap.isNull():
            return False
        self.pmap = pixmap
        self._update()
        return True
    
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update()
    
    def _update(self): # The underscore is there because QLabel already has self.update
        if self.pmap:
            self.setPixmap(self.pmap.scaled(self.size(),
                                            Qt.AspectRatioMode.KeepAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation))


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
            minimum = max(self.screen.total_sum(), self.screen.column_sum(0)[0], self.screen.row_sum(0)[0], 1)
            maximum = sum(topics[t]["total"] for t in topics)
        elif row == 0:
            total, random_present = self.screen.column_sum(col)
            minimum = total if total else 0
            level = level_names[col - 1]
            maximum = levels[level]
        elif col == 0:
            total, random_present = self.screen.row_sum(row)
            minimum = total if total else -1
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
        
        self.files = []
        self.header_file = None
        self.save_folder = None
        
        self.topics = {}
        self.levels = {}
        
        main_layout = QVBoxLayout(self)
        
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
        self.questions_table.setItem(0, 0, QTableWidgetItem("1"))
        self.questions_table.cellChanged.connect(self.questions_table_cell_changed)
        self.questions_table.setItemDelegate(IntDelegate(self, self.questions_table))
        questions_layout.addWidget(self.questions_table)
        
        tables.addLayout(opened_files_layout)
        tables.addLayout(questions_layout)
        main_layout.addLayout(tables)
        
        footer_layout = QHBoxLayout()
        
        self.generate_tests_button = QPushButton(_("Generate tests"))
        self.generate_tests_button.clicked.connect(self.generate_tests_button_action)
        self.generate_tests_button.setEnabled(False)
        self.generate_tests_button.setToolTip(_("Open question files to generate tests!"))
        footer_layout.addWidget(self.generate_tests_button, 7)
        
        tests_amount_layout = QHBoxLayout()
        tests_amount_label = QLabel("Amount of tests")
        self.tests_amount_spinner = QSpinBox(minimum=1)
        tests_amount_layout.addWidget(tests_amount_label)
        tests_amount_layout.addWidget(self.tests_amount_spinner)
        footer_layout.addLayout(tests_amount_layout, 3)
        
        main_layout.addLayout(footer_layout)
    
    def open_header_file_action(self):
        file, i = QFileDialog.getOpenFileName(None, _("Open a file"), str(Path.home()),
                                              "Word file (*.docx);;All files (*)")
        if not file:
            return
        
        self.header_file = file
    
    def open_test_files_action(self):
        files, i = QFileDialog.getOpenFileNames(None, _("Open files"), str(Path.home()),
                                                "Word files (*.docx);;All files (*)")
        if not files:
            return
        
        self.files = list(files)
        
        if not self.save_folder:
            self.generate_tests_button.setToolTip(_("Choose the save location!"))
        else:
            self.generate_tests_button.setToolTip("")
            self.generate_tests_button.setEnabled(True)
        
        self.topics, self.levels = question_counter_old(files)
        
        self.opened_files_table.blockSignals(True)
        self.questions_table.blockSignals(True)
        
        # Filling the headers in both tables
        self.opened_files_table.setColumnCount(2 + len(self.levels))
        self.questions_table.setColumnCount(1 + len(self.levels))
        for c, l in enumerate(self.levels):
            self.opened_files_table.setHorizontalHeaderItem(c + 2, QTableWidgetItem(str(l)))
            self.questions_table.setHorizontalHeaderItem(c + 1, QTableWidgetItem(str(l)))
            self.questions_table.setItem(0, c + 1, QTableWidgetItem("0"))
        
        # Filling the self.opened_files_table
        self.opened_files_table.setRowCount(1 + len(self.topics))
        item = QTableWidgetItem("All topics")
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.opened_files_table.setItem(0, 0, item)
        item = QTableWidgetItem(str(sum(self.topics[t]["total"] for t in self.topics)))
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.opened_files_table.setItem(0, 1, item)
        for c, l in enumerate(self.levels):
            item = QTableWidgetItem(str(sum(self.topics[t].get(l, 0) for t in self.topics)))
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.opened_files_table.setItem(0, c + 2, item)
        for r, t in enumerate(self.topics):
            for c, v in enumerate((t, str(self.topics[t]["total"]))):
                item = QTableWidgetItem(v)
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.opened_files_table.setItem(r + 1, c, item)
            for c, l in enumerate(self.levels):
                if l not in self.topics[t]:
                    value = 0
                else:
                    value = self.topics[t][l]
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.opened_files_table.setItem(r + 1, c + 2, item)
        self.opened_files_table.blockSignals(False)
        
        # Filling the self.questions_table
        self.questions_table.item(0, 0).setText("1")
        self.questions_table.setRowCount(len(self.topics) + 1)
        for r, t in enumerate(self.topics):
            vheader = QTableWidgetItem(t)
            self.questions_table.setVerticalHeaderItem(r + 1, vheader)
            item = QTableWidgetItem("-1")
            item.setToolTip(str(self.topics[t]["total"]))
            self.questions_table.setItem(r + 1, 0, item)
            for c, l in enumerate(self.levels):
                if l in self.topics[t]:
                    item = QTableWidgetItem("-1")
                    item.setToolTip(str(self.topics[t][l]))
                    self.questions_table.setItem(r + 1, c + 1, item)
                else:
                    item = QTableWidgetItem("0")
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    item.setToolTip(_("No files with both this topic and this level opened"))
                    self.questions_table.setItem(r + 1, c + 1, item)
        self.questions_table.blockSignals(False)
        
    
    def choose_tests_save_folder_action(self):
        folder = QFileDialog.getExistingDirectory(None, _("Save as"), str(Path.home()))
        if not folder:
            return
        
        self.save_folder = folder
        if self.files:
            self.generate_tests_button.setEnabled(True)
            self.generate_tests_button.setToolTip("")
    
    def generate_tests_button_action(self):
        try:
            table = self.questions_table
            table.setEnabled(False)
            self.generate_tests_button.setEnabled(False)
            for r in range(1, table.rowCount()):
                total_item = table.item(r, 0)
                total, random_present = self.row_sum(r)
                if not random_present and int(total_item.text()) > total:
                    topic = table.verticalHeaderItem(r).text()
                    box = QMessageBox(self)
                    box.setText(_("Mistake in the set amounts of questions!"))
                    box.setDetailedText(_("Total per topic %(topic)s is set to %(value)s, while the sum of the question amounts is %(sum)s")
                                        % {"topic": topic, "value": total_item.text(), "sum": total})
                    set_total_to = box.addButton(_("Set %(topic)s total to %(sum)s") % {"topic": topic, "sum": total}, QMessageBox.ButtonRole.AcceptRole)
                    edit_table = box.addButton(_("Edit the table"), QMessageBox.ButtonRole.RejectRole)
                    box.exec()
                    if box.clickedButton() == set_total_to:
                        total_item.setText(str(total))
                    else:
                        return
            
            for c in range(1, table.columnCount()):
                total_item = table.item(0, c)
                total, random_present = self.column_sum(c)
                if not random_present and int(total_item.text()) > total:
                    level = table.horizontalHeaderItem(c).text()
                    box = QMessageBox(self)
                    box.setText(_("Mistake in the set amounts of questions!"))
                    box.setDetailedText(_("Total per level %(level)s is set to %(value)s, while the sum of the question amounts is %(sum)s")
                                        % {"level": level, "value": total_item.text(), "sum": total})
                    set_total_to = box.addButton(_("Set %(level)s total to %(sum)s") % {"level": level, "sum": total}, QMessageBox.ButtonRole.AcceptRole)
                    edit_table = box.addButton(_("Edit the table"), QMessageBox.ButtonRole.RejectRole)
                    box.exec()
                    if box.clickedButton() == set_total_to:
                        total_item.setText(str(total))
                    else:
                        return
        finally:
            self.questions_table.setEnabled(True)
            self.generate_tests_button.setEnabled(True)
    
    def column_sum(self, col):
        table = self.questions_table
        values = []
        negative_present = False
        for r in range(1, table.rowCount()):
            item = table.item(r, col)
            if item is None:
                continue
            v = int(item.text())
            if v == -1:
                negative_present = True
            values.append(v)
        return sum(non_negative(values)), negative_present
    
    def row_sum(self, row):
        table = self.questions_table
        values = []
        negative_present = False
        for c in range(1, table.columnCount()):
            item = table.item(row, c)
            if item is None:
                continue
            v = int(item.text())
            if v == -1:
                negative_present = True
            values.append(v)
        return sum(non_negative(values)), negative_present
    
    def total_sum(self):
        total = 0
        for i in range(1, self.questions_table.rowCount()):
            s, _ = self.row_sum(i)
            total += s
        return total
        
    
    def questions_table_cell_changed(self, row, col):
        table = self.questions_table
        table.blockSignals(True)
        try:
            if row == 0 and col == 0:  # If the cell is the grand total
                return
            if row == 0:  # If the cell is one of the per level totals
                total, random_present = self.row_sum(0)
                level_total_item = table.item(0, 0)
                if total > int(level_total_item.text()):
                    level_total_item.setText(str(total))
                return
            if col == 0:  # If the cell is one of the per topic totals
                v, p = self.column_sum(0)
                topic_total_item = table.item(0, 0)
                if int(topic_total_item.text()) == -1 and p:
                    pass
                elif v > int(topic_total_item.text()):
                    topic_total_item.setText(str(v))
                return
            row_val, rp = self.row_sum(row)
            col_val, cp = self.column_sum(col)
            topic_item = table.item(row, 0)
            level_item = table.item(0, col)
            if row_val > int(topic_item.text()):
                if not rp:
                    topic_item.setText(str(row_val))
            if col_val > int(level_item.text()):
                if not cp:
                    level_item.setText(str(col_val))
            total = max(self.total_sum(), self.column_sum(0)[0], self.row_sum(0)[0])
            total_questions_cell = table.item(0, 0)
            if total > int(total_questions_cell.text()):
                total_questions_cell.setText(str(total))
        finally:
            table.blockSignals(False)


class GradeScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QHBoxLayout(self)
        
        self.answers_table = QTableWidget()
        self.answers_table.setColumnCount(5)
        layout.addWidget(self.answers_table)
        
        image_placeholder = QLabel("The scanned test's image will be there")
        image_placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(image_placeholder)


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
        
        # GenerateScreen actions:
        
        open_header_file = QAction(_("Open header file..."), self)
        open_header_file.triggered.connect(self.generate_screen.open_header_file_action)
        file_menu.addAction(open_header_file)
        
        open_test_files = QAction(_("Open test files..."), self)
        open_test_files.triggered.connect(self.generate_screen.open_test_files_action)
        file_menu.addAction(open_test_files)
        
        choose_tests_save_folder = QAction(_("Choose tests save folder..."), self)
        choose_tests_save_folder.triggered.connect(self.generate_screen.choose_tests_save_folder_action)
        file_menu.addAction(choose_tests_save_folder)
        
        #GradeScreen actions
        
        open_scanned_tests = QAction(_("Open scanned tests"), self)
        open_scanned_tests.setVisible(False)
        
        file_menu.addAction(open_scanned_tests)
        
        scan_tests = QAction(_("Scan tests"), self)
        scan_tests.setVisible(False)
        
        file_menu.addAction(scan_tests)
        
        file_menu.addSeparator()
        
        quit_action = QAction(_("&Quit"), self)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)
        
        self.screens_file_actions = {self.generate_screen: [open_header_file, open_test_files, choose_tests_save_folder],
                                     self.grade_screen: [open_scanned_tests, scan_tests]}
    
    def update_menus(self, index):
        for i, s in enumerate(self.screens_file_actions):
            if self.tabs.currentWidget() == s:
                for a in self.screens_file_actions[s]:
                    a.setVisible(True)
            else:
                for a in self.screens_file_actions[s]:
                    a.setVisible(False)


def run():
    setup()
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
