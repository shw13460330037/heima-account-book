from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QDialog, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QComboBox, QInputDialog,
    QDateEdit, QTimeEdit, QTextEdit, QTableWidget, QTableWidgetItem,
    QTabWidget, QSplitter, QMessageBox, QHeaderView,
    QFrame, QGridLayout
)
from PyQt5.QtCore import Qt, QDate, QTime, QDateTime
from PyQt5.QtGui import QFont, QColor
import matplotlib
import matplotlib.pyplot as plt
from matplotlib import font_manager
import os as _os
_FONT_PATH = r"C:\Windows\Fonts\msyh.ttc"
if _os.path.exists(_FONT_PATH):
    font_manager.fontManager.addfont(_FONT_PATH)
    _zh_font = font_manager.FontProperties(fname=_FONT_PATH)
    matplotlib.rcParams['font.family'] = _zh_font.get_name()
matplotlib.rcParams['axes.unicode_minus'] = False
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from datetime import datetime
import os

from data.database import Database


class AddRecordDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.parent = parent
        self.setWindowTitle("记一笔")
        self.setFixedSize(420, 420)
        self.setModal(True)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.setStyleSheet("""
            QDialog {
                background-color: #FAFAFA;
            }
            QLabel {
                color: #424242;
                font-weight: bold;
            }
            QLineEdit, QComboBox, QTextEdit, QDateEdit, QTimeEdit {
                background-color: white;
                border: 2px solid #E0E0E0;
                border-radius: 10px;
                padding: 8px;
                font-size: 13px;
            }
            QLineEdit:focus, QComboBox:focus, QTextEdit:focus, QDateEdit:focus, QTimeEdit:focus {
                border: 2px solid #4CAF50;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox QAbstractItemView {
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                background-color: white;
                selection-background-color: #E8F5E9;
                selection-color: #2E7D32;
            }
        """)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        title_label = QLabel("记一笔")
        title_label.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        title_label.setStyleSheet("color: #4CAF50;")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)

        amount_layout = QHBoxLayout()
        amount_label = QLabel("金额")
        amount_label.setFont(QFont("Microsoft YaHei", 12))
        amount_label.setMinimumWidth(70)
        self.amount_edit = QLineEdit()
        self.amount_edit.setFont(QFont("Microsoft YaHei", 14))
        self.amount_edit.setPlaceholderText("请输入金额")
        self.amount_edit.setMinimumHeight(36)
        amount_unit = QLabel("元")
        amount_unit.setFont(QFont("Microsoft YaHei", 12))
        amount_unit.setStyleSheet("color: #757575;")
        amount_layout.addWidget(amount_label)
        amount_layout.addWidget(self.amount_edit)
        amount_layout.addWidget(amount_unit)
        layout.addLayout(amount_layout)

        parent_layout = QHBoxLayout()
        parent_label = QLabel("一级分类")
        parent_label.setFont(QFont("Microsoft YaHei", 12))
        parent_label.setMinimumWidth(70)
        self.parent_combo = QComboBox()
        self.parent_combo.setFont(QFont("Microsoft YaHei", 12))
        self.parent_combo.setMinimumHeight(36)
        parent_layout.addWidget(parent_label)
        parent_layout.addWidget(self.parent_combo)
        layout.addLayout(parent_layout)

        sub_layout = QHBoxLayout()
        sub_label = QLabel("二级分类")
        sub_label.setFont(QFont("Microsoft YaHei", 12))
        sub_label.setMinimumWidth(70)
        self.sub_combo = QComboBox()
        self.sub_combo.setFont(QFont("Microsoft YaHei", 12))
        self.sub_combo.setMinimumHeight(36)
        sub_layout.addWidget(sub_label)
        sub_layout.addWidget(self.sub_combo)
        layout.addLayout(sub_layout)

        time_layout = QHBoxLayout()
        time_label = QLabel("时间")
        time_label.setFont(QFont("Microsoft YaHei", 12))
        time_label.setMinimumWidth(70)
        self.date_edit = QDateEdit(QDate.currentDate())
        self.date_edit.setFont(QFont("Microsoft YaHei", 12))
        self.date_edit.setDisplayFormat("yyyy-MM-dd")
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setMinimumHeight(36)
        self.time_edit = QTimeEdit(QTime.currentTime())
        self.time_edit.setFont(QFont("Microsoft YaHei", 12))
        self.time_edit.setDisplayFormat("HH:mm:ss")
        self.time_edit.setMinimumHeight(36)
        time_layout.addWidget(time_label)
        time_layout.addWidget(self.date_edit)
        time_layout.addWidget(self.time_edit)
        layout.addLayout(time_layout)

        note_layout = QVBoxLayout()
        note_label = QLabel("备注（可选）")
        note_label.setFont(QFont("Microsoft YaHei", 12))
        self.note_edit = QTextEdit()
        self.note_edit.setFont(QFont("Microsoft YaHei", 12))
        self.note_edit.setMaximumHeight(70)
        self.note_edit.setPlaceholderText("写点什么...")
        note_layout.addWidget(note_label)
        note_layout.addWidget(self.note_edit)
        layout.addLayout(note_layout)

        button_layout = QHBoxLayout()
        button_layout.setSpacing(16)
        save_btn = QPushButton("保存")
        save_btn.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px 32px;
                border-radius: 10px;
                border: none;
            }
            QPushButton:hover {
                background-color: #43A047;
            }
            QPushButton:pressed {
                background-color: #388E3C;
            }
        """)
        save_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn = QPushButton("取消")
        cancel_btn.setFont(QFont("Microsoft YaHei", 12))
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #F5F5F5;
                color: #757575;
                padding: 10px 32px;
                border-radius: 10px;
                border: none;
            }
            QPushButton:hover {
                background-color: #EEEEEE;
            }
            QPushButton:pressed {
                background-color: #E0E0E0;
            }
        """)
        cancel_btn.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

        self.setLayout(layout)

        save_btn.clicked.connect(self.save_record)
        cancel_btn.clicked.connect(self.reject)
        self.parent_combo.currentTextChanged.connect(self.update_sub_categories)

        self.load_categories()

    def load_categories(self):
        categories = self.db.get_categories()
        self.parent_combo.clear()
        self.parent_combo.addItems(categories.keys())

    def update_sub_categories(self, parent_name):
        sub_categories = self.db.get_sub_categories(parent_name)
        self.sub_combo.clear()
        self.sub_combo.addItems(sub_categories)

    def save_record(self):
        amount_text = self.amount_edit.text().strip()
        if not amount_text:
            QMessageBox.warning(self, "提示", "请输入金额")
            return

        try:
            amount = float(amount_text)
            if amount <= 0:
                QMessageBox.warning(self, "提示", "金额必须大于0")
                return
        except ValueError:
            QMessageBox.warning(self, "提示", "金额格式不正确")
            return

        parent_category = self.parent_combo.currentText()
        sub_category = self.sub_combo.currentText()

        date_str = self.date_edit.date().toString("yyyy-MM-dd")
        time_str = self.time_edit.time().toString("HH:mm:ss")
        record_time = f"{date_str} {time_str}"

        note = self.note_edit.toPlainText().strip()

        self.db.add_record(amount, parent_category, sub_category, record_time, note)
        QMessageBox.information(self, "提示", "记账成功！")
        self.accept()


class CategoryManagerDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.parent = parent
        self.setWindowTitle("分类管理")
        self.setFixedSize(650, 520)
        self.setModal(True)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.setStyleSheet("""
            QDialog {
                background-color: #FAFAFA;
            }
            QLabel {
                color: #424242;
            }
            QComboBox {
                background-color: white;
                border: 2px solid #E0E0E0;
                border-radius: 10px;
                padding: 8px;
                font-size: 13px;
                min-height: 36px;
            }
            QComboBox:focus {
                border: 2px solid #2196F3;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox QAbstractItemView {
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                background-color: white;
                selection-background-color: #E3F2FD;
                selection-color: #1565C0;
            }
        """)
        self.init_ui()
        self.load_parent_categories()

    def create_section(self, title, color, add_callback, rename_callback, delete_callback):
        section = QFrame()
        section.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 16px;
                border: 1px solid rgba(0, 0, 0, 0.05);
            }}
        """)
        section_layout = QVBoxLayout(section)
        section_layout.setSpacing(16)
        section_layout.setContentsMargins(20, 20, 20, 20)

        title_label = QLabel(title)
        title_label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        title_label.setStyleSheet(f"color: {color};")
        title_label.setAlignment(Qt.AlignCenter)
        section_layout.addWidget(title_label)

        combo = QComboBox()
        combo.setFont(QFont("Microsoft YaHei", 12))
        combo.setMinimumHeight(40)
        section_layout.addWidget(combo)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        add_btn = QPushButton("添加")
        add_btn.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        add_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                padding: 8px 16px;
                border-radius: 8px;
                border: none;
            }}
            QPushButton:hover {{
                background-color: {self.darken_color(color)};
            }}
        """)
        add_btn.setCursor(Qt.PointingHandCursor)

        rename_btn = QPushButton("重命名")
        rename_btn.setFont(QFont("Microsoft YaHei", 10))
        rename_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                padding: 8px 16px;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
        """)
        rename_btn.setCursor(Qt.PointingHandCursor)

        delete_btn = QPushButton("删除")
        delete_btn.setFont(QFont("Microsoft YaHei", 10))
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #E53935;
                color: white;
                padding: 8px 16px;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background-color: #C62828;
            }
        """)
        delete_btn.setCursor(Qt.PointingHandCursor)

        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(rename_btn)
        btn_layout.addWidget(delete_btn)
        section_layout.addLayout(btn_layout)

        add_btn.clicked.connect(add_callback)
        rename_btn.clicked.connect(rename_callback)
        delete_btn.clicked.connect(delete_callback)

        return section, combo

    def darken_color(self, color):
        color_map = {
            "#2196F3": "#1976D2",
            "#4CAF50": "#388E3C",
        }
        return color_map.get(color, color)

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(24, 24, 24, 24)

        title_label = QLabel("分类管理")
        title_label.setFont(QFont("Microsoft YaHei", 20, QFont.Bold))
        title_label.setStyleSheet("color: #2196F3;")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)

        main_layout = QHBoxLayout()
        main_layout.setSpacing(20)

        left_section, self.parent_list = self.create_section(
            "一级分类", "#2196F3",
            self.add_parent_category, self.rename_parent_category, self.delete_parent_category
        )
        main_layout.addWidget(left_section)

        right_section, self.sub_list = self.create_section(
            "二级分类", "#4CAF50",
            self.add_sub_category, self.rename_sub_category, self.delete_sub_category
        )
        main_layout.addWidget(right_section)

        layout.addLayout(main_layout)

        tip_label = QLabel("提示：删除分类后，相关记录会自动归到\"其他支出-未分类\"")
        tip_label.setFont(QFont("Microsoft YaHei", 10))
        tip_label.setStyleSheet("color: #90A4AE;")
        tip_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(tip_label)

        close_btn = QPushButton("关闭")
        close_btn.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #9E9E9E;
                color: white;
                padding: 10px 32px;
                border-radius: 10px;
                border: none;
            }
            QPushButton:hover {
                background-color: #757575;
            }
        """)
        close_btn.setCursor(Qt.PointingHandCursor)
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        self.setLayout(layout)

        close_btn.clicked.connect(self.accept)
        self.parent_list.currentTextChanged.connect(self.load_sub_categories)

    def load_parent_categories(self):
        parents = self.db.get_parent_categories()
        self.parent_list.clear()
        self.parent_list.addItems(parents)

    def load_sub_categories(self, parent_name):
        if not parent_name:
            self.sub_list.clear()
            return
        subs = self.db.get_sub_categories(parent_name)
        self.sub_list.clear()
        self.sub_list.addItems(subs)

    def add_parent_category(self):
        text, ok = QInputDialog.getText(self, "添加一级分类", "请输入一级分类名称：")
        if ok and text.strip():
            name = text.strip()
            if name in self.db.get_parent_categories():
                QMessageBox.warning(self, "提示", "该分类已存在")
                return
            self.db.add_parent_category(name)
            self.load_parent_categories()
            self.parent_list.setCurrentText(name)
            QMessageBox.information(self, "提示", "添加成功！")

    def rename_parent_category(self):
        old_name = self.parent_list.currentText()
        if not old_name:
            QMessageBox.warning(self, "提示", "请先选择一级分类")
            return
        if old_name == "其他支出":
            QMessageBox.warning(self, "提示", "不能重命名\"其他支出\"分类")
            return
        text, ok = QInputDialog.getText(self, "重命名一级分类", "请输入新名称：", text=old_name)
        if ok and text.strip():
            new_name = text.strip()
            if new_name == old_name:
                return
            if new_name in self.db.get_parent_categories():
                QMessageBox.warning(self, "提示", "该分类名称已存在")
                return
            self.db.rename_parent_category(old_name, new_name)
            self.load_parent_categories()
            self.parent_list.setCurrentText(new_name)
            QMessageBox.information(self, "提示", "重命名成功！")

    def delete_parent_category(self):
        parent_name = self.parent_list.currentText()
        if not parent_name:
            QMessageBox.warning(self, "提示", "请先选择一级分类")
            return
        if parent_name == "其他支出":
            QMessageBox.warning(self, "提示", "不能删除\"其他支出\"分类")
            return
        reply = QMessageBox.question(self, "确认删除",
                                     f"确定要删除一级分类\"{parent_name}\"吗？\n该分类下的所有记录将归到\"其他支出-未分类\"",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.db.delete_parent_category(parent_name)
            self.load_parent_categories()
            QMessageBox.information(self, "提示", "删除成功！")

    def add_sub_category(self):
        parent_name = self.parent_list.currentText()
        if not parent_name:
            QMessageBox.warning(self, "提示", "请先选择一级分类")
            return
        text, ok = QInputDialog.getText(self, "添加二级分类", "请输入二级分类名称：")
        if ok and text.strip():
            name = text.strip()
            subs = self.db.get_sub_categories(parent_name)
            if name in subs:
                QMessageBox.warning(self, "提示", "该二级分类已存在")
                return
            self.db.add_category(parent_name, name)
            self.load_sub_categories(parent_name)
            self.sub_list.setCurrentText(name)
            QMessageBox.information(self, "提示", "添加成功！")

    def rename_sub_category(self):
        parent_name = self.parent_list.currentText()
        old_name = self.sub_list.currentText()
        if not parent_name:
            QMessageBox.warning(self, "提示", "请先选择一级分类")
            return
        if not old_name:
            QMessageBox.warning(self, "提示", "请先选择二级分类")
            return
        if old_name == "未分类":
            QMessageBox.warning(self, "提示", "不能重命名\"未分类\"")
            return
        text, ok = QInputDialog.getText(self, "重命名二级分类", "请输入新名称：", text=old_name)
        if ok and text.strip():
            new_name = text.strip()
            if new_name == old_name:
                return
            subs = self.db.get_sub_categories(parent_name)
            if new_name in subs:
                QMessageBox.warning(self, "提示", "该二级分类名称已存在")
                return
            self.db.rename_sub_category(parent_name, old_name, new_name)
            self.load_sub_categories(parent_name)
            self.sub_list.setCurrentText(new_name)
            QMessageBox.information(self, "提示", "重命名成功！")

    def delete_sub_category(self):
        parent_name = self.parent_list.currentText()
        sub_name = self.sub_list.currentText()
        if not parent_name:
            QMessageBox.warning(self, "提示", "请先选择一级分类")
            return
        if not sub_name:
            QMessageBox.warning(self, "提示", "请先选择二级分类")
            return
        if sub_name == "未分类":
            QMessageBox.warning(self, "提示", "不能删除\"未分类\"")
            return
        reply = QMessageBox.question(self, "确认删除",
                                     f"确定要删除二级分类\"{sub_name}\"吗？\n该分类下的所有记录将归到\"其他支出-未分类\"",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.db.delete_category(parent_name, sub_name)
            self.load_sub_categories(parent_name)
            QMessageBox.information(self, "提示", "删除成功！")


class RecordTable(QTableWidget):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.init_table()
        self.load_records()

    def init_table(self):
        self.setColumnCount(6)
        self.setHorizontalHeaderLabels(["时间", "一级分类", "二级分类", "金额", "备注", "操作"])
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.setFont(QFont("Microsoft YaHei", 11))
        self.verticalHeader().setVisible(False)
        self.setShowGrid(False)
        self.setAlternatingRowColors(True)
        self.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: none;
                border-radius: 12px;
            }
            QHeaderView::section {
                background-color: #F5F5F5;
                color: #333;
                padding: 10px;
                border: none;
                font-weight: bold;
                font-size: 12px;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #EEEEEE;
            }
            QTableWidget::item:selected {
                background-color: #E3F2FD;
                color: #1976D2;
            }
        """)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.setSelectionMode(QTableWidget.SingleSelection)

    def load_records(self):
        self.setRowCount(0)
        records = self.db.get_all_records()
        for row, record in enumerate(records):
            self.insertRow(row)
            self.setRowHeight(row, 42)
            self.setItem(row, 0, QTableWidgetItem(record['record_time']))
            self.setItem(row, 1, QTableWidgetItem(record['parent_category']))
            self.setItem(row, 2, QTableWidgetItem(record['sub_category']))
            amount_item = QTableWidgetItem(f"¥{record['amount']:.2f}")
            amount_item.setForeground(QColor("#E53935"))
            amount_item.setFont(QFont("Microsoft YaHei", 11, QFont.Bold))
            self.setItem(row, 3, amount_item)
            self.setItem(row, 4, QTableWidgetItem(record['note']))

            delete_btn = QPushButton("删除")
            delete_btn.setStyleSheet("""
                QPushButton {
                    color: #E53935;
                    border: 1px solid #E53935;
                    border-radius: 6px;
                    padding: 4px 12px;
                    background-color: transparent;
                }
                QPushButton:hover {
                    background-color: #FFEBEE;
                }
            """)
            delete_btn.setCursor(Qt.PointingHandCursor)
            delete_btn.clicked.connect(lambda checked, rid=record['id']: self.delete_record(rid))
            self.setCellWidget(row, 5, delete_btn)

    def delete_record(self, record_id):
        reply = QMessageBox.question(self, "确认删除", "确定要删除这条记录吗？",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.db.delete_record(record_id)
            self.load_records()
            if hasattr(self.parent(), 'refresh_summary'):
                self.parent().refresh_summary()


class SummaryWidget(QWidget):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.card_configs = [
            ("今日支出", "#E3F2FD", "#1976D2", "#0D47A1"),
            ("本月支出", "#E8F5E9", "#388E3C", "#1B5E20"),
            ("累计支出", "#FFF3E0", "#F57C00", "#E65100"),
        ]
        self.init_ui()
        self.refresh_summary()

    def create_card(self, title, bg_color, amount_color, title_color):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border-radius: 16px;
                border: 1px solid rgba(0, 0, 0, 0.05);
            }}
        """)
        card.setMinimumHeight(100)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 16, 16, 16)
        card_layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setFont(QFont("Microsoft YaHei", 12))
        title_label.setStyleSheet(f"color: {title_color};")
        title_label.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(title_label)

        amount_label = QLabel("¥0.00")
        amount_label.setFont(QFont("Microsoft YaHei", 22, QFont.Bold))
        amount_label.setStyleSheet(f"color: {amount_color};")
        amount_label.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(amount_label)

        return card, amount_label

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignTop)
        layout.setSpacing(16)
        layout.setContentsMargins(0, 0, 0, 0)

        self.cards = []
        for title, bg_color, amount_color, title_color in self.card_configs:
            card, amount_label = self.create_card(title, bg_color, amount_color, title_color)
            self.cards.append(amount_label)
            layout.addWidget(card)

        self.setLayout(layout)

    def refresh_summary(self):
        today = datetime.now().strftime("%Y-%m-%d")
        today_total = self.db.get_daily_summary(today)
        self.cards[0].setText(f"¥{today_total:.2f}")

        now = datetime.now()
        month_total = self.db.get_monthly_summary(now.year, now.month)
        self.cards[1].setText(f"¥{month_total:.2f}")

        records = self.db.get_all_records()
        total = sum(record['amount'] for record in records)
        self.cards[2].setText(f"¥{total:.2f}")


class StatWidget(QWidget):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.init_ui()
        self.refresh_stats()

    def init_ui(self):
        layout = QVBoxLayout()

        self.figure = plt.figure(figsize=(10, 5), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        self.toolbar = NavigationToolbar(self.canvas, self)
        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)

        summary_label = QLabel("分类统计明细")
        summary_label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        layout.addWidget(summary_label)

        self.summary_table = QTableWidget()
        self.summary_table.setColumnCount(3)
        self.summary_table.setHorizontalHeaderLabels(["一级分类", "金额", "占比"])
        self.summary_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.summary_table.setFont(QFont("Microsoft YaHei", 11))
        self.summary_table.verticalHeader().setVisible(False)
        self.summary_table.setShowGrid(False)
        self.summary_table.setAlternatingRowColors(True)
        self.summary_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: none;
                border-radius: 12px;
            }
            QHeaderView::section {
                background-color: #F5F5F5;
                color: #333;
                padding: 10px;
                border: none;
                font-weight: bold;
                font-size: 12px;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #EEEEEE;
            }
            QTableWidget::item:selected {
                background-color: #E3F2FD;
                color: #1976D2;
            }
        """)
        self.summary_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.summary_table.setSelectionMode(QTableWidget.SingleSelection)
        layout.addWidget(self.summary_table)

        self.setLayout(layout)

    def refresh_stats(self):
        plt.switch_backend('Agg')
        self.figure.clear()

        parent_summary = self.db.get_parent_category_summary()
        if parent_summary:
            labels = [row['parent_category'] for row in parent_summary]
            values = [row['total'] for row in parent_summary]
            total = sum(values)

            colors = ['#4CAF50', '#2196F3', '#FF9800', '#E91E63', '#9C27B0',
                      '#00BCD4', '#FFC107', '#795548', '#607D8B', '#F44336']

            ax1 = self.figure.add_subplot(121)
            if len(labels) == 1:
                wedges, texts, autotexts = ax1.pie(
                    values, labels=None, colors=colors[:len(values)],
                    autopct='%1.1f%%', startangle=90,
                    textprops={'fontsize': 12, 'color': 'white', 'fontweight': 'bold'}
                )
                ax1.set_title(f'分类支出占比\n（{labels[0]}）', fontsize=14, pad=15)
            else:
                wedges, texts, autotexts = ax1.pie(
                    values, labels=None, colors=colors[:len(values)],
                    autopct='%1.1f%%', startangle=90, pctdistance=0.75,
                    textprops={'fontsize': 11, 'color': 'white', 'fontweight': 'bold'}
                )
                ax1.legend(wedges, labels, title="分类",
                           loc="center left", bbox_to_anchor=(1.0, 0.5),
                           fontsize=10, title_fontsize=11)
                ax1.set_title('分类支出占比', fontsize=14, pad=15)

            ax2 = self.figure.add_subplot(122)
            bar_colors = colors[:len(labels)]
            bars = ax2.bar(labels, values, color=bar_colors, edgecolor='white', linewidth=1)
            ax2.set_title('分类支出金额', fontsize=14, pad=15)
            ax2.set_ylabel('金额（元）', fontsize=11)

            y_max = max(values) if values else 1
            ax2.set_ylim(0, y_max * 1.20)
            ax2.tick_params(axis='x', rotation=0, labelsize=10)
            ax2.tick_params(axis='y', labelsize=10)
            ax2.spines['top'].set_visible(False)
            ax2.spines['right'].set_visible(False)
            ax2.grid(axis='y', alpha=0.3, linestyle='--')

            for bar, value in zip(bars, values):
                height = bar.get_height()
                label_y = height + y_max * 0.02
                ax2.text(bar.get_x() + bar.get_width() / 2., label_y,
                         f'¥{height:.2f}', ha='center', va='bottom',
                         fontsize=10, fontweight='bold')

        self.figure.tight_layout()
        self.canvas.draw()

        self.summary_table.setRowCount(0)
        for row, record in enumerate(parent_summary):
            self.summary_table.insertRow(row)
            self.summary_table.setRowHeight(row, 40)
            self.summary_table.setItem(row, 0, QTableWidgetItem(record['parent_category']))
            amount_item = QTableWidgetItem(f"¥{record['total']:.2f}")
            amount_item.setForeground(QColor("#E53935"))
            amount_item.setFont(QFont("Microsoft YaHei", 11, QFont.Bold))
            self.summary_table.setItem(row, 1, amount_item)
            if total > 0:
                self.summary_table.setItem(row, 2, QTableWidgetItem(f"{(record['total']/total)*100:.1f}%"))
            else:
                self.summary_table.setItem(row, 2, QTableWidgetItem("0%"))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.setWindowTitle("黑马记账本")
        self.setGeometry(100, 100, 900, 600)
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        central_widget.setStyleSheet("""
            QWidget {
                background-color: #FAFAFA;
            }
        """)
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)

        header_layout = QHBoxLayout()
        title_label = QLabel("黑马记账本")
        title_label.setFont(QFont("Microsoft YaHei", 24, QFont.Bold))
        title_label.setStyleSheet("color: #1565C0;")
        header_layout.addWidget(title_label)

        subtitle_label = QLabel("简单记录，智慧理财")
        subtitle_label.setFont(QFont("Microsoft YaHei", 11))
        subtitle_label.setStyleSheet("color: #90A4AE; margin-left: 10px;")
        header_layout.addWidget(subtitle_label)
        header_layout.addStretch()

        add_btn = QPushButton("+ 记一笔")
        add_btn.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px 24px;
                border-radius: 10px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #43A047;
            }
            QPushButton:pressed {
                background-color: #388E3C;
            }
        """)
        add_btn.setCursor(Qt.PointingHandCursor)
        header_layout.addWidget(add_btn)

        category_btn = QPushButton("分类管理")
        category_btn.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        category_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                padding: 10px 24px;
                border-radius: 10px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #1565C0;
            }
        """)
        category_btn.setCursor(Qt.PointingHandCursor)
        header_layout.addWidget(category_btn)

        layout.addLayout(header_layout)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #E0E0E0;
                border-radius: 4px;
            }
        """)

        left_widget = QWidget()
        left_widget.setStyleSheet("background-color: transparent;")
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(16)
        self.summary_widget = SummaryWidget(self.db, self)
        left_layout.addWidget(self.summary_widget)
        left_layout.addStretch()
        splitter.addWidget(left_widget)

        right_widget = QWidget()
        right_widget.setStyleSheet("background-color: transparent;")
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)

        tab_widget = QTabWidget()
        tab_widget.setFont(QFont("Microsoft YaHei", 12))
        tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background-color: white;
                border-radius: 16px;
                padding: 16px;
            }
            QTabBar::tab {
                background-color: #F5F5F5;
                color: #757575;
                padding: 10px 24px;
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
                margin-right: 4px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: white;
                color: #1976D2;
            }
            QTabBar::tab:hover:!selected {
                background-color: #EEEEEE;
            }
        """)

        self.record_table = RecordTable(self.db, self)
        tab_widget.addTab(self.record_table, "收支明细")

        self.stat_widget = StatWidget(self.db, self)
        tab_widget.addTab(self.stat_widget, "统计分析")

        right_layout.addWidget(tab_widget)
        splitter.addWidget(right_widget)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)
        layout.addWidget(splitter)

        add_btn.clicked.connect(self.open_add_dialog)
        category_btn.clicked.connect(self.open_category_manager)

    def open_add_dialog(self):
        self.dialog = AddRecordDialog(self.db, self)
        self.dialog.exec_()
        self.refresh_data()

    def open_category_manager(self):
        self.category_dialog = CategoryManagerDialog(self.db, self)
        self.category_dialog.exec_()
        self.refresh_data()

    def refresh_data(self):
        self.record_table.load_records()
        self.summary_widget.refresh_summary()
        self.stat_widget.refresh_stats()

    def refresh_summary(self):
        self.summary_widget.refresh_summary()
