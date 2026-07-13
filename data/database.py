import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '../data/account.db')

DEFAULT_CATEGORIES = [
    ("餐饮美食", "早餐"),
    ("餐饮美食", "午餐"),
    ("餐饮美食", "晚餐"),
    ("餐饮美食", "夜宵"),
    ("餐饮美食", "零食饮料"),
    ("餐饮美食", "外卖"),
    ("餐饮美食", "聚餐"),
    ("交通出行", "公交地铁"),
    ("交通出行", "出租车/网约车"),
    ("交通出行", "加油"),
    ("交通出行", "停车费"),
    ("交通出行", "高铁/火车"),
    ("交通出行", "飞机"),
    ("交通出行", "共享单车"),
    ("购物消费", "服装鞋帽"),
    ("购物消费", "数码电子"),
    ("购物消费", "日用品"),
    ("购物消费", "美妆护肤"),
    ("购物消费", "家居家电"),
    ("购物消费", "图书文具"),
    ("居家生活", "房租/房贷"),
    ("居家生活", "水电燃气"),
    ("居家生活", "物业费"),
    ("居家生活", "宽带网络"),
    ("居家生活", "生活用品"),
    ("医疗健康", "门诊看病"),
    ("医疗健康", "药品购买"),
    ("医疗健康", "体检"),
    ("医疗健康", "健身运动"),
    ("医疗健康", "保健品"),
    ("文娱休闲", "电影演出"),
    ("文娱休闲", "游戏充值"),
    ("文娱休闲", "旅游度假"),
    ("文娱休闲", "兴趣爱好"),
    ("文娱休闲", "订阅会员"),
    ("人情社交", "红包礼金"),
    ("人情社交", "礼物"),
    ("人情社交", "请客"),
    ("人情社交", "捐赠"),
    ("教育学习", "培训课程"),
    ("教育学习", "书籍资料"),
    ("教育学习", "考试报名"),
    ("教育学习", "在线学习"),
    ("金融保险", "保险费用"),
    ("金融保险", "理财投资"),
    ("金融保险", "信用卡年费"),
    ("金融保险", "贷款还款"),
    ("其他支出", "杂项"),
    ("其他支出", "未分类"),
]


class Database:
    def __init__(self):
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        self.conn = None
        self.connect()
        self.init_tables()

    def connect(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row

    def init_tables(self):
        cursor = self.conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                parent_name TEXT NOT NULL,
                name TEXT NOT NULL,
                UNIQUE(parent_name, name)
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                parent_category TEXT NOT NULL,
                sub_category TEXT NOT NULL,
                record_time TEXT NOT NULL,
                note TEXT DEFAULT '',
                created_at TEXT NOT NULL
            )
        ''')

        cursor.execute('''
            SELECT COUNT(*) FROM categories
        ''')
        count = cursor.fetchone()[0]
        if count == 0:
            for parent, sub in DEFAULT_CATEGORIES:
                cursor.execute('''
                    INSERT OR IGNORE INTO categories (parent_name, name)
                    VALUES (?, ?)
                ''', (parent, sub))

        self.conn.commit()

    def add_record(self, amount, parent_category, sub_category, record_time, note=''):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO records (amount, parent_category, sub_category, record_time, note, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (amount, parent_category, sub_category, record_time, note, datetime.now().isoformat()))
        self.conn.commit()
        return cursor.lastrowid

    def get_records(self, start_date=None, end_date=None):
        cursor = self.conn.cursor()
        query = '''
            SELECT * FROM records
            ORDER BY record_time DESC
        '''
        params = []
        if start_date and end_date:
            query = '''
                SELECT * FROM records
                WHERE record_time BETWEEN ? AND ?
                ORDER BY record_time DESC
            '''
            params = [start_date, end_date]
        cursor.execute(query, params)
        return cursor.fetchall()

    def get_all_records(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM records
            ORDER BY record_time DESC
        ''')
        return cursor.fetchall()

    def get_categories(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT DISTINCT parent_name FROM categories
            ORDER BY parent_name
        ''')
        parents = [row['parent_name'] for row in cursor.fetchall()]

        categories = {}
        for parent in parents:
            cursor.execute('''
                SELECT name FROM categories WHERE parent_name = ?
                ORDER BY name
            ''', (parent,))
            subs = [row['name'] for row in cursor.fetchall()]
            categories[parent] = subs
        return categories

    def get_parent_categories(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT DISTINCT parent_name FROM categories
            ORDER BY parent_name
        ''')
        return [row['parent_name'] for row in cursor.fetchall()]

    def get_sub_categories(self, parent_name):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT name FROM categories WHERE parent_name = ?
            ORDER BY name
        ''', (parent_name,))
        return [row['name'] for row in cursor.fetchall()]

    def add_category(self, parent_name, sub_name):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT OR IGNORE INTO categories (parent_name, name)
            VALUES (?, ?)
        ''', (parent_name, sub_name))
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_category(self, parent_name, sub_name):
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE records
            SET parent_category = '其他支出', sub_category = '未分类'
            WHERE parent_category = ? AND sub_category = ?
        ''', (parent_name, sub_name))
        cursor.execute('''
            DELETE FROM categories WHERE parent_name = ? AND name = ?
        ''', (parent_name, sub_name))
        self.conn.commit()

    def rename_parent_category(self, old_name, new_name):
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE categories SET parent_name = ? WHERE parent_name = ?
        ''', (new_name, old_name))
        cursor.execute('''
            UPDATE records SET parent_category = ? WHERE parent_category = ?
        ''', (new_name, old_name))
        self.conn.commit()
        return cursor.rowcount > 0

    def rename_sub_category(self, parent_name, old_name, new_name):
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE categories SET name = ? WHERE parent_name = ? AND name = ?
        ''', (new_name, parent_name, old_name))
        cursor.execute('''
            UPDATE records SET sub_category = ? WHERE parent_category = ? AND sub_category = ?
        ''', (new_name, parent_name, old_name))
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_parent_category(self, parent_name):
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE records
            SET parent_category = '其他支出', sub_category = '未分类'
            WHERE parent_category = ?
        ''', (parent_name,))
        cursor.execute('''
            DELETE FROM categories WHERE parent_name = ?
        ''', (parent_name,))
        self.conn.commit()

    def add_parent_category(self, parent_name):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT OR IGNORE INTO categories (parent_name, name)
            VALUES (?, '未分类')
        ''', (parent_name,))
        self.conn.commit()
        return cursor.rowcount > 0

    def update_record(self, record_id, amount, parent_category, sub_category, record_time, note=''):
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE records
            SET amount = ?, parent_category = ?, sub_category = ?, record_time = ?, note = ?
            WHERE id = ?
        ''', (amount, parent_category, sub_category, record_time, note, record_id))
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_record(self, record_id):
        cursor = self.conn.cursor()
        cursor.execute('''
            DELETE FROM records WHERE id = ?
        ''', (record_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def get_monthly_summary(self, year, month):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT SUM(amount) as total FROM records
            WHERE strftime('%Y', record_time) = ? AND strftime('%m', record_time) = ?
        ''', (str(year), f'{month:02d}'))
        result = cursor.fetchone()
        return result['total'] or 0.0

    def get_daily_summary(self, date_str):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT SUM(amount) as total FROM records
            WHERE date(record_time) = ?
        ''', (date_str,))
        result = cursor.fetchone()
        return result['total'] or 0.0

    def get_category_summary(self, start_date=None, end_date=None):
        cursor = self.conn.cursor()
        query = '''
            SELECT parent_category, sub_category, SUM(amount) as total
            FROM records
            GROUP BY parent_category, sub_category
            ORDER BY total DESC
        '''
        params = []
        if start_date and end_date:
            query = '''
                SELECT parent_category, sub_category, SUM(amount) as total
                FROM records
                WHERE record_time BETWEEN ? AND ?
                GROUP BY parent_category, sub_category
                ORDER BY total DESC
            '''
            params = [start_date, end_date]
        cursor.execute(query, params)
        return cursor.fetchall()

    def get_parent_category_summary(self, start_date=None, end_date=None):
        cursor = self.conn.cursor()
        query = '''
            SELECT parent_category, SUM(amount) as total
            FROM records
            GROUP BY parent_category
            ORDER BY total DESC
        '''
        params = []
        if start_date and end_date:
            query = '''
                SELECT parent_category, SUM(amount) as total
                FROM records
                WHERE record_time BETWEEN ? AND ?
                GROUP BY parent_category
                ORDER BY total DESC
            '''
            params = [start_date, end_date]
        cursor.execute(query, params)
        return cursor.fetchall()

    def get_daily_trend(self, year, month):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT date(record_time) as day, SUM(amount) as total
            FROM records
            WHERE strftime('%Y', record_time) = ? AND strftime('%m', record_time) = ?
            GROUP BY date(record_time)
            ORDER BY day
        ''', (str(year), f'{month:02d}'))
        return cursor.fetchall()

    def close(self):
        if self.conn:
            self.conn.close()
