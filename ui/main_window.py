from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QDialog, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QComboBox,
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
        self.setFixedSize(400, 380)
        self.setModal(True)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        amount_layout = QHBoxLayout()
        amount_label = QLabel("金额：")
        amount_label.setFont(QFont("Microsoft YaHei", 12))
        self.amount_edit = QLineEdit()
        self.amount_edit.setFont(QFont("Microsoft YaHei", 14))
        self.amount_edit.setPlaceholderText("请输入金额")
        amount_unit = QLabel("元")
        amount_unit.setFont(QFont("Microsoft YaHei", 12))
        amount_layout.addWidget(amount_label)
        amount_layout.addWidget(self.amount_edit)
        amount_layout.addWidget(amount_unit)
        layout.addLayout(amount_layout)

        parent_layout = QHBoxLayout()
        parent_label = QLabel("一级分类：")
        parent_label.setFont(QFont("Microsoft YaHei", 12))
        self.parent_combo = QComboBox()
        self.parent_combo.setFont(QFont("Microsoft YaHei", 12))
        parent_layout.addWidget(parent_label)
        parent_layout.addWidget(self.parent_combo)
        layout.addLayout(parent_layout)

        sub_layout = QHBoxLayout()
        sub_label = QLabel("二级分类：")
        sub_label.setFont(QFont("Microsoft YaHei", 12))
        self.sub_combo = QComboBox()
        self.sub_combo.setFont(QFont("Microsoft YaHei", 12))
        sub_layout.addWidget(sub_label)
        sub_layout.addWidget(self.sub_combo)
        layout.addLayout(sub_layout)

        time_layout = QHBoxLayout()
        time_label = QLabel("时间：")
        time_label.setFont(QFont("Microsoft YaHei", 12))
        self.date_edit = QDateEdit(QDate.currentDate())
        self.date_edit.setFont(QFont("Microsoft YaHei", 12))
        self.date_edit.setDisplayFormat("yyyy-MM-dd")
        self.date_edit.setCalendarPopup(True)
        self.time_edit = QTimeEdit(QTime.currentTime())
        self.time_edit.setFont(QFont("Microsoft YaHei", 12))
        self.time_edit.setDisplayFormat("HH:mm:ss")
        time_layout.addWidget(time_label)
        time_layout.addWidget(self.date_edit)
        time_layout.addWidget(self.time_edit)
        layout.addLayout(time_layout)

        note_layout = QVBoxLayout()
        note_label = QLabel("备注（可选）：")
        note_label.setFont(QFont("Microsoft YaHei", 12))
        self.note_edit = QTextEdit()
        self.note_edit.setFont(QFont("Microsoft YaHei", 12))
        self.note_edit.setMaximumHeight(60)
        note_layout.addWidget(note_label)
        note_layout.addWidget(self.note_edit)
        layout.addLayout(note_layout)

        button_layout = QHBoxLayout()
        save_btn = QPushButton("保存")
        save_btn.setFont(QFont("Microsoft YaHei", 12))
        save_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px 24px; border-radius: 4px;")
        cancel_btn = QPushButton("取消")
        cancel_btn.setFont(QFont("Microsoft YaHei", 12))
        cancel_btn.setStyleSheet("background-color: #f44336; color: white; padding: 8px 24px; border-radius: 4px;")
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

    def load_records(self):
        self.setRowCount(0)
        records = self.db.get_all_records()
        for row, record in enumerate(records):
            self.insertRow(row)
            self.setItem(row, 0, QTableWidgetItem(record['record_time']))
            self.setItem(row, 1, QTableWidgetItem(record['parent_category']))
            self.setItem(row, 2, QTableWidgetItem(record['sub_category']))
            amount_item = QTableWidgetItem(f"¥{record['amount']:.2f}")
            amount_item.setForeground(QColor("#f44336"))
            self.setItem(row, 3, amount_item)
            self.setItem(row, 4, QTableWidgetItem(record['note']))

            delete_btn = QPushButton("删除")
            delete_btn.setStyleSheet("color: #f44336; border: none;")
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
        self.init_ui()
        self.refresh_summary()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignTop)

        summary_frame = QFrame()
        summary_frame.setStyleSheet("QFrame { background-color: #f5f5f5; border-radius: 8px; padding: 16px; }")
        grid_layout = QGridLayout(summary_frame)

        today_label = QLabel("今日支出")
        today_label.setFont(QFont("Microsoft YaHei", 12))
        grid_layout.addWidget(today_label, 0, 0)

        self.today_amount = QLabel("¥0.00")
        self.today_amount.setFont(QFont("Microsoft YaHei", 20, QFont.Bold))
        self.today_amount.setStyleSheet("color: #f44336;")
        grid_layout.addWidget(self.today_amount, 0, 1)

        month_label = QLabel("本月支出")
        month_label.setFont(QFont("Microsoft YaHei", 12))
        grid_layout.addWidget(month_label, 1, 0)

        self.month_amount = QLabel("¥0.00")
        self.month_amount.setFont(QFont("Microsoft YaHei", 20, QFont.Bold))
        self.month_amount.setStyleSheet("color: #f44336;")
        grid_layout.addWidget(self.month_amount, 1, 1)

        total_label = QLabel("累计支出")
        total_label.setFont(QFont("Microsoft YaHei", 12))
        grid_layout.addWidget(total_label, 2, 0)

        self.total_amount = QLabel("¥0.00")
        self.total_amount.setFont(QFont("Microsoft YaHei", 20, QFont.Bold))
        self.total_amount.setStyleSheet("color: #f44336;")
        grid_layout.addWidget(self.total_amount, 2, 1)

        layout.addWidget(summary_frame)
        self.setLayout(layout)

    def refresh_summary(self):
        today = datetime.now().strftime("%Y-%m-%d")
        today_total = self.db.get_daily_summary(today)
        self.today_amount.setText(f"¥{today_total:.2f}")

        now = datetime.now()
        month_total = self.db.get_monthly_summary(now.year, now.month)
        self.month_amount.setText(f"¥{month_total:.2f}")

        records = self.db.get_all_records()
        total = sum(record['amount'] for record in records)
        self.total_amount.setText(f"¥{total:.2f}")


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
            self.summary_table.setItem(row, 0, QTableWidgetItem(record['parent_category']))
            self.summary_table.setItem(row, 1, QTableWidgetItem(f"¥{record['total']:.2f}"))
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
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        header_layout = QHBoxLayout()
        title_label = QLabel("黑马记账本")
        title_label.setFont(QFont("Microsoft YaHei", 20, QFont.Bold))
        title_label.setStyleSheet("color: #333;")
        header_layout.addWidget(title_label)
        header_layout.addStretch()

        add_btn = QPushButton("记一笔")
        add_btn.setFont(QFont("Microsoft YaHei", 12))
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 8px 24px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        header_layout.addWidget(add_btn)
        layout.addLayout(header_layout)

        splitter = QSplitter(Qt.Horizontal)

        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        self.summary_widget = SummaryWidget(self.db, self)
        left_layout.addWidget(self.summary_widget)
        splitter.addWidget(left_widget)

        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)

        tab_widget = QTabWidget()
        tab_widget.setFont(QFont("Microsoft YaHei", 12))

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

    def open_add_dialog(self):
        self.dialog = AddRecordDialog(self.db, self)
        self.dialog.exec_()
        self.refresh_data()

    def refresh_data(self):
        self.record_table.load_records()
        self.summary_widget.refresh_summary()
        self.stat_widget.refresh_stats()

    def refresh_summary(self):
        self.summary_widget.refresh_summary()
