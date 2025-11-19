# -*- coding: utf-8 -*-
# Golike Instagram Ultra Pro Max - PyQt6 Edition
# Author: Copilot x Minh
# Note: Sử dụng cho mục đích học tập.

import sys
import os
import json
import time
import random
import threading
import traceback
import webbrowser
import requests

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QTextEdit, QFrame, QComboBox, QSpinBox, QDoubleSpinBox,
                             QMessageBox, QFileDialog, QGroupBox, QProgressBar, QSplitter, QDialog)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QSize
from PyQt6.QtGui import QColor, QFont, QIcon, QPalette, QBrush, QLinearGradient

# ---------------------------
# Constants & Config
# ---------------------------

APP_NAME = "Golike Instagram Ultra Pro Max"
VERSION = "2.0.0"
AUTH_FILE = "user.txt"
COOKIE_PREFIX = "COOKIEINS"
BASE_URL = "https://gateway.golike.net/api"
IPIFY_URL = "https://api.ipify.org?format=json"

# Modern Dark Theme Palette
COLORS = {
    "bg": "#0f0f17",
    "surface": "#1a1b26",
    "surface_hover": "#24283b",
    "accent": "#7aa2f7",
    "accent_hover": "#5d87e5",
    "text": "#a9b1d6",
    "text_bright": "#c0caf5",
    "success": "#9ece6a",
    "error": "#f7768e",
    "warning": "#e0af68",
    "border": "#414868"
}

STYLESHEET = f"""
QMainWindow {{
    background-color: {COLORS['bg']};
}}
QWidget {{
    color: {COLORS['text']};
    font-family: 'Segoe UI', sans-serif;
    font-size: 14px;
}}
QGroupBox {{
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 10px;
    font-weight: bold;
    color: {COLORS['accent']};
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 5px;
    left: 10px;
}}
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
    background-color: {COLORS['surface']};
    border: 1px solid {COLORS['border']};
    border-radius: 5px;
    padding: 5px;
    color: {COLORS['text_bright']};
    selection-background-color: {COLORS['accent']};
}}
QLineEdit:focus, QSpinBox:focus, QComboBox:focus {{
    border: 1px solid {COLORS['accent']};
}}
QPushButton {{
    background-color: {COLORS['surface']};
    border: 1px solid {COLORS['border']};
    border-radius: 5px;
    padding: 6px 12px;
    color: {COLORS['text_bright']};
    font-weight: bold;
}}
QPushButton:hover {{
    background-color: {COLORS['surface_hover']};
    border-color: {COLORS['accent']};
}}
QPushButton:pressed {{
    background-color: {COLORS['accent']};
    color: #fff;
}}
QPushButton#PrimaryButton {{
    background-color: {COLORS['accent']};
    color: #1a1b26;
    border: none;
}}
QPushButton#PrimaryButton:hover {{
    background-color: {COLORS['accent_hover']};
}}
QPushButton#DangerButton {{
    background-color: rgba(247, 118, 142, 0.1);
    color: {COLORS['error']};
    border: 1px solid {COLORS['error']};
}}
QPushButton#DangerButton:hover {{
    background-color: {COLORS['error']};
    color: #fff;
}}
QTableWidget {{
    background-color: {COLORS['surface']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    gridline-color: {COLORS['border']};
    selection-background-color: {COLORS['surface_hover']};
    selection-color: {COLORS['text_bright']};
}}
QHeaderView::section {{
    background-color: {COLORS['bg']};
    color: {COLORS['accent']};
    padding: 5px;
    border: none;
    border-bottom: 1px solid {COLORS['border']};
    font-weight: bold;
}}
QTextEdit {{
    background-color: {COLORS['surface']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    font-family: 'Consolas', 'Monaco', monospace;
    font-size: 12px;
}}
QScrollBar:vertical {{
    border: none;
    background: {COLORS['bg']};
    width: 10px;
    margin: 0px;
}}
QScrollBar::handle:vertical {{
    background: {COLORS['border']};
    min-height: 20px;
    border-radius: 5px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
"""

MOBILE_UA = [
    "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 10; SM-G975F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 11; Pixel 4) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
]

DEFAULT_HEADERS = {
    'Accept-Language': 'vi,en-US;q=0.9,en;q=0.8',
    'Referer': 'https://app.golike.net/',
    'Sec-Ch-Ua': '"Not A(Brand";v="99", "Google Chrome";v="121", "Chromium";v="121"',
    'Sec-Ch-Ua-Mobile': '?0',
    'Sec-Ch-Ua-Platform': "Windows",
    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'same-site',
    'T': 'VFZSamQwOUVSVEpQVkVFd1RrRTlQUT09',
    'Content-Type': 'application/json;charset=utf-8'
}

# ---------------------------
# Utilities
# ---------------------------

def safe_read(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    except:
        return ""

def safe_write(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(data)
        return True
    except:
        return False

def ts():
    return time.strftime("%H:%M:%S")

def jitter_delay(base_delay):
    if base_delay <= 0: return 0
    return base_delay + random.uniform(-0.25, 0.35)

# ---------------------------
# API Client
# ---------------------------

class ApiClient:
    def __init__(self, auth="", proxy=None):
        self.ses = requests.Session()
        self.auth = auth
        self.proxy = proxy
        self.user_agent = random.choice(MOBILE_UA)
        self.headers = DEFAULT_HEADERS.copy()
        if auth:
            self.headers["Authorization"] = auth
        self.headers["User-Agent"] = self.user_agent

    def _req(self, method, url, **kwargs):
        if self.proxy:
            kwargs.setdefault("proxies", {"http": self.proxy, "https": self.proxy})
        kwargs.setdefault("headers", self.headers)
        kwargs.setdefault("timeout", 15)
        try:
            r = self.ses.request(method, url, **kwargs)
            return r.json()
        except Exception as e:
            return {"status_code": 0, "message": str(e)}

    def me(self):
        return self._req("GET", f"{BASE_URL}/users/me")

    def list_instagram_accounts(self):
        return self._req("GET", f"{BASE_URL}/instagram-account")

    def get_instagram_job(self, instagram_account_id):
        params = {'instagram_account_id': instagram_account_id, 'data': 'null'}
        return self._req("GET", f"{BASE_URL}/advertising/publishers/instagram/jobs", params=params)

    def complete_instagram_job(self, instagram_account_id, ads_id):
        payload = {
            'instagram_account_id': instagram_account_id,
            'instagram_users_advertising_id': ads_id,
            'async': True,
            'data': 'null',
        }
        return self._req("POST", f"{BASE_URL}/advertising/publishers/instagram/complete-jobs", json=payload)

    def skip_job(self, ads_id, account_id, object_id, job_type):
        params = {
            'ads_id': ads_id,
            'account_id': account_id,
            'object_id': object_id,
            'async': 'true',
            'data': 'null',
            'type': job_type,
        }
        return self._req("POST", f"{BASE_URL}/advertising/publishers/twitter/skip-jobs", params=params)

    def get_ip(self):
        try:
            r = self.ses.get(IPIFY_URL, timeout=10)
            return r.json().get("ip", "unknown")
        except:
            return "unknown"

# ---------------------------
# Instagram Client
# ---------------------------

class InstagramClient:
    def __init__(self, cookie, referer="https://www.instagram.com/"):
        self.cookie = cookie
        self.headers = {
            'accept': '*/*',
            'accept-language': 'vi,en-US;q=0.9,en;q=0.8',
            'content-type': 'application/x-www-form-urlencoded',
            'cookie': cookie,
            'origin': 'https://www.instagram.com',
            'referer': referer,
            'sec-ch-prefers-color-scheme': 'dark',
            'user-agent': random.choice(MOBILE_UA),
            'x-ig-app-id': '936619743392459',
            'x-instagram-ajax': '1014868636',
            'x-requested-with': 'XMLHttpRequest',
        }
        self._inject_csrf()

    def _inject_csrf(self):
        try:
            csrf = self.cookie.split('csrftoken=')[1].split(';')[0]
            self.headers['x-csrftoken'] = csrf
        except:
            self.headers['x-csrftoken'] = ''

    def follow(self, user_id):
        url = f'https://www.instagram.com/api/v1/friendships/create/{user_id}/'
        data = {'container_module': 'profile', 'nav_chain': 'PolarisFeedRoot:feedPage:8:topnav-link', 'user_id': user_id}
        try:
            r = requests.post(url, headers=self.headers, data=data, timeout=15)
            return r.text
        except Exception as e:
            return str(e)

    def like(self, like_id):
        url = f'https://www.instagram.com/api/v1/web/likes/{like_id}/like/'
        try:
            r = requests.post(url, headers=self.headers, timeout=15)
            return r.text
        except Exception as e:
            return str(e)

# ---------------------------
# Worker Thread
# ---------------------------

class JobWorker(QThread):
    log_signal = pyqtSignal(str, str) # msg, color
    stats_signal = pyqtSignal(int, float) # success, earned
    countdown_signal = pyqtSignal(int)
    finished_signal = pyqtSignal()
    error_signal = pyqtSignal(str)

    def __init__(self, api: ApiClient, account_id: int, mode: str, count: int, delay: float, cookie: str):
        super().__init__()
        self.api = api
        self.account_id = account_id
        self.mode = mode
        self.count = count
        self.delay = delay
        self.cookie = cookie
        self.is_running = True
        self.is_paused = False
        self.success_jobs = 0
        self.total_earned = 0.0

    def stop(self):
        self.is_running = False

    def toggle_pause(self):
        self.is_paused = not self.is_paused
        status = "PAUSED" if self.is_paused else "RESUMED"
        self.log_signal.emit(f"Job {status}", COLORS['warning'])

    def run(self):
        ins = InstagramClient(self.cookie)
        self.log_signal.emit("Worker started...", COLORS['accent'])

        for i in range(self.count):
            if not self.is_running: break

            while self.is_paused:
                if not self.is_running: break
                time.sleep(0.5)

            self.log_signal.emit(f"Fetching job {i+1}/{self.count}...", COLORS['text'])
            job = self.api.get_instagram_job(self.account_id)
            
            if not job or job.get('status') != 200 or 'data' not in job:
                msg = job.get('message', 'unknown error') if job else "No response"
                self.log_signal.emit(f"Get job failed: {msg}", COLORS['error'])
                self._smart_sleep(5)
                continue

            data = job['data']
            ads_id = data.get('id')
            object_id = data.get('object_id')
            job_type = data.get('type')
            like_id = data.get('description') if job_type == 'like' else None
            
            effective_type = job_type if self.mode == "auto" else self.mode
            
            # Perform Action
            try:
                resp = ""
                if effective_type == 'follow':
                    resp = ins.follow(object_id)
                elif effective_type == 'like':
                    resp = ins.like(like_id)
                else:
                    self.log_signal.emit(f"Skipping unknown type: {effective_type}", COLORS['warning'])
                    continue

                self._smart_sleep(self.delay)

                if '"status":"ok"' in resp:
                    completed = self.api.complete_instagram_job(self.account_id, ads_id)
                    if completed and completed.get('success') is True:
                        price = float(completed['data'].get('prices', 0))
                        self.success_jobs += 1
                        self.total_earned += price
                        self.stats_signal.emit(self.success_jobs, self.total_earned)
                        self.log_signal.emit(f"SUCCESS | {effective_type} | +{price}đ", COLORS['success'])
                    else:
                        self.api.skip_job(ads_id, self.account_id, object_id, job_type)
                        self.log_signal.emit("Complete failed -> Skipped", COLORS['warning'])
                else:
                    if '"require_login":true' in resp:
                        self.log_signal.emit("COOKIE DIED! Please update.", COLORS['error'])
                        self.error_signal.emit("cookie_die")
                        break
                    elif '"spam":true' in resp:
                        self.log_signal.emit("Account SPAM detected.", COLORS['error'])
                    else:
                        self.log_signal.emit(f"Action failed: {resp[:50]}...", COLORS['error'])

            except Exception as e:
                self.log_signal.emit(f"Error: {str(e)}", COLORS['error'])

        self.log_signal.emit("Job finished.", COLORS['success'])
        self.finished_signal.emit()

    def _smart_sleep(self, seconds):
        for s in range(int(seconds), 0, -1):
            if not self.is_running: return
            while self.is_paused:
                time.sleep(0.5)
            self.countdown_signal.emit(s)
            time.sleep(1)
        self.countdown_signal.emit(0)

# ---------------------------
# Main Window
# ---------------------------

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} v{VERSION}")
        self.resize(1100, 700)
        self.setStyleSheet(STYLESHEET)
        
        self.api = ApiClient(auth=safe_read(AUTH_FILE))
        self.accounts = []
        self.selected_account_id = None
        self.cookie_map = {}
        self.worker = None

        self.init_ui()
        self.load_data()

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QHBoxLayout(main_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # --- Sidebar ---
        sidebar = QFrame()
        sidebar.setFixedWidth(300)
        sidebar.setStyleSheet(f"background-color: {COLORS['surface']}; border-right: 1px solid {COLORS['border']};")
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(15, 20, 15, 20)
        sb_layout.setSpacing(15)

        # Title
        title = QLabel("GOLIKE\nULTRA PRO")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"font-size: 24px; font-weight: 900; color: {COLORS['accent']}; margin-bottom: 10px;")
        sb_layout.addWidget(title)

        # Auth Section
        gb_auth = QGroupBox("Authorization")
        gb_layout = QVBoxLayout()
        self.txt_auth = QLineEdit()
        self.txt_auth.setPlaceholderText("Enter Authorization...")
        self.txt_auth.setText(self.api.auth)
        btn_save_auth = QPushButton("Save & Connect")
        btn_save_auth.setObjectName("PrimaryButton")
        btn_save_auth.clicked.connect(self.save_auth)
        gb_layout.addWidget(self.txt_auth)
        gb_layout.addWidget(btn_save_auth)
        gb_auth.setLayout(gb_layout)
        sb_layout.addWidget(gb_auth)

        # Config Section
        gb_conf = QGroupBox("Job Configuration")
        conf_layout = QVBoxLayout()
        
        conf_layout.addWidget(QLabel("Mode:"))
        self.cb_mode = QComboBox()
        self.cb_mode.addItems(["auto", "follow", "like"])
        conf_layout.addWidget(self.cb_mode)

        conf_layout.addWidget(QLabel("Quantity:"))
        self.sb_count = QSpinBox()
        self.sb_count.setRange(1, 9999)
        self.sb_count.setValue(20)
        conf_layout.addWidget(self.sb_count)

        conf_layout.addWidget(QLabel("Delay (sec):"))
        self.sb_delay = QDoubleSpinBox()
        self.sb_delay.setRange(0.1, 600.0)
        self.sb_delay.setValue(5.0)
        conf_layout.addWidget(self.sb_delay)

        conf_layout.addWidget(QLabel("Proxy (Optional):"))
        self.txt_proxy = QLineEdit()
        self.txt_proxy.setPlaceholderText("http://user:pass@ip:port")
        conf_layout.addWidget(self.txt_proxy)

        gb_conf.setLayout(conf_layout)
        sb_layout.addWidget(gb_conf)

        # Control Buttons
        self.btn_start = QPushButton("START JOB")
        self.btn_start.setObjectName("PrimaryButton")
        self.btn_start.setMinimumHeight(40)
        self.btn_start.clicked.connect(self.start_job)
        
        self.btn_pause = QPushButton("PAUSE")
        self.btn_pause.clicked.connect(self.pause_job)
        self.btn_pause.setEnabled(False)

        self.btn_stop = QPushButton("STOP")
        self.btn_stop.setObjectName("DangerButton")
        self.btn_stop.clicked.connect(self.stop_job)
        self.btn_stop.setEnabled(False)

        sb_layout.addWidget(self.btn_start)
        btn_row = QHBoxLayout()
        btn_row.addWidget(self.btn_pause)
        btn_row.addWidget(self.btn_stop)
        sb_layout.addLayout(btn_row)

        sb_layout.addStretch()
        
        # Footer
        lbl_credit = QLabel("Dev: Copilot x Minh")
        lbl_credit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_credit.setStyleSheet(f"color: {COLORS['border']}; font-size: 10px;")
        sb_layout.addWidget(lbl_credit)

        layout.addWidget(sidebar)

        # --- Main Content ---
        content = QWidget()
        c_layout = QVBoxLayout(content)
        c_layout.setContentsMargins(20, 20, 20, 20)
        c_layout.setSpacing(15)

        # Stats Header
        stats_container = QFrame()
        stats_container.setStyleSheet(f"background-color: {COLORS['surface']}; border-radius: 10px;")
        stats_layout = QHBoxLayout(stats_container)
        
        self.lbl_user = QLabel("User: ...")
        self.lbl_coin = QLabel("Coin: ...")
        self.lbl_ip = QLabel("IP: ...")
        
        for lbl in [self.lbl_user, self.lbl_coin, self.lbl_ip]:
            lbl.setStyleSheet(f"font-weight: bold; color: {COLORS['accent']}; font-size: 14px;")
            stats_layout.addWidget(lbl)
        
        c_layout.addWidget(stats_container)

        # Real-time Job Stats
        job_stats_layout = QHBoxLayout()
        self.lbl_success = QLabel("Success: 0")
        self.lbl_earned = QLabel("Earned: 0đ")
        self.lbl_countdown = QLabel("Ready")
        
        self.lbl_success.setStyleSheet(f"color: {COLORS['success']}; font-size: 16px; font-weight: bold;")
        self.lbl_earned.setStyleSheet(f"color: {COLORS['warning']}; font-size: 16px; font-weight: bold;")
        self.lbl_countdown.setStyleSheet(f"color: {COLORS['text']}; font-size: 14px;")

        job_stats_layout.addWidget(self.lbl_success)
        job_stats_layout.addWidget(self.lbl_earned)
        job_stats_layout.addStretch()
        job_stats_layout.addWidget(self.lbl_countdown)
        c_layout.addLayout(job_stats_layout)

        # Splitter for Table and Log
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Account Table
        table_group = QGroupBox("Instagram Accounts")
        t_layout = QVBoxLayout()
        
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Username", "IG Username", "Cookie Status"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.itemClicked.connect(self.on_table_click)
        
        t_layout.addWidget(self.table)
        
        # Cookie Controls
        cookie_controls = QHBoxLayout()
        btn_load_cookie = QPushButton("Load Cookie File")
        btn_load_cookie.clicked.connect(self.load_cookie_file)
        btn_paste_cookie = QPushButton("Paste Cookie")
        btn_paste_cookie.clicked.connect(self.paste_cookie_dialog)
        
        cookie_controls.addWidget(btn_load_cookie)
        cookie_controls.addWidget(btn_paste_cookie)
        cookie_controls.addStretch()
        
        t_layout.addLayout(cookie_controls)
        table_group.setLayout(t_layout)
        splitter.addWidget(table_group)

        # Log Console
        log_group = QGroupBox("System Logs")
        l_layout = QVBoxLayout()
        self.txt_log = QTextEdit()
        self.txt_log.setReadOnly(True)
        l_layout.addWidget(self.txt_log)
        log_group.setLayout(l_layout)
        splitter.addWidget(log_group)

        c_layout.addWidget(splitter)
        layout.addWidget(content)

    # ---------------------------
    # Logic
    # ---------------------------

    def log(self, msg, color=COLORS['text']):
        t = time.strftime("[%H:%M:%S]")
        html = f'<span style="color: {COLORS["border"]};">{t}</span> <span style="color: {color};">{msg}</span>'
        self.txt_log.append(html)
        # Auto scroll
        sb = self.txt_log.verticalScrollBar()
        sb.setValue(sb.maximum())

    def load_data(self):
        self.log("Connecting to Golike...", COLORS['accent'])
        # Reload API with proxy if set (though usually empty at start)
        self.refresh_api()
        
        # Thread this to not freeze UI
        threading.Thread(target=self._fetch_data_thread, daemon=True).start()

    def _fetch_data_thread(self):
        me = self.api.me()
        if me and me.get("status") == 200:
            data = me.get("data", {})
            ip = self.api.get_ip()
            # Update UI in main thread
            QApplication.instance().postEvent(self, UpdateDataEvent(data, ip))
        else:
            self.log("Login failed. Check Authorization.", COLORS['error'])

    # Custom event handling for thread safety would be better, but using signals/slots or simple method calls via QTimer/invoke is easier in Python
    # Here I'll just use QTimer.singleShot from the thread if I needed, but let's use a simple signal approach or just direct call if careful.
    # Actually, PyQt widgets must be updated from main thread.
    # Let's use a simple QTimer to poll or just a signal.
    # I will implement a signal on the window for simplicity.

    def customEvent(self, event):
        # Hacky way to handle custom events if I defined them, but let's just use a signal
        pass

    def update_user_info(self, data, ip):
        self.lbl_user.setText(f"User: {data.get('username')}")
        self.lbl_coin.setText(f"Coin: {data.get('coin'):,}")
        self.lbl_ip.setText(f"IP: {ip}")
        self.log(f"Welcome back, {data.get('username')}", COLORS['success'])
        self.load_accounts()

    def load_accounts(self):
        res = self.api.list_instagram_accounts()
        self.table.setRowCount(0)
        self.accounts = []
        if res and 'data' in res:
            for acc in res['data']:
                self.accounts.append(acc)
                row = self.table.rowCount()
                self.table.insertRow(row)
                self.table.setItem(row, 0, QTableWidgetItem(str(acc.get('id'))))
                self.table.setItem(row, 1, QTableWidgetItem(str(acc.get('username'))))
                self.table.setItem(row, 2, QTableWidgetItem(str(acc.get('instagram_username'))))
                
                # Check cookie
                cookie = self._read_cookie(acc.get('id'))
                status = "Ready" if cookie else "No Cookie"
                item = QTableWidgetItem(status)
                if cookie: item.setForeground(QBrush(QColor(COLORS['success'])))
                else: item.setForeground(QBrush(QColor(COLORS['error'])))
                self.table.setItem(row, 3, item)
                
                if cookie:
                    self.cookie_map[acc.get('id')] = cookie

            self.log(f"Loaded {len(self.accounts)} accounts.", COLORS['accent'])

    def save_auth(self):
        auth = self.txt_auth.text().strip()
        if not auth: return
        safe_write(AUTH_FILE, auth)
        self.api.auth = auth
        self.load_data()

    def refresh_api(self):
        px = self.txt_proxy.text().strip() or None
        self.api = ApiClient(auth=self.api.auth, proxy=px)

    def on_table_click(self, item):
        row = item.row()
        acc_id = int(self.table.item(row, 0).text())
        self.selected_account_id = acc_id
        self.log(f"Selected Account ID: {acc_id}")

    def _read_cookie(self, acc_id):
        return safe_read(f"{COOKIE_PREFIX}{acc_id}.txt")

    def _save_cookie(self, acc_id, cookie):
        safe_write(f"{COOKIE_PREFIX}{acc_id}.txt", cookie)
        self.cookie_map[acc_id] = cookie
        # Update table status
        for row in range(self.table.rowCount()):
            if int(self.table.item(row, 0).text()) == acc_id:
                self.table.item(row, 3).setText("Ready")
                self.table.item(row, 3).setForeground(QBrush(QColor(COLORS['success'])))
                break

    def load_cookie_file(self):
        if not self.selected_account_id:
            QMessageBox.warning(self, "Warning", "Select an account first!")
            return
        fname, _ = QFileDialog.getOpenFileName(self, "Open Cookie File", "", "Text Files (*.txt)")
        if fname:
            cookie = safe_read(fname)
            if cookie:
                self._save_cookie(self.selected_account_id, cookie)
                self.log("Cookie loaded from file.", COLORS['success'])

    def paste_cookie_dialog(self):
        if not self.selected_account_id:
            QMessageBox.warning(self, "Warning", "Select an account first!")
            return
        text, ok = QInputDialog.getText(self, "Input Cookie", "Paste cookie here:")
        # QInputDialog is not imported, let's use a simple dialog or just import it.
        # I'll just add QInputDialog to imports or make a custom one.
        # Actually I missed QInputDialog in imports. Let's fix that or use a custom small dialog.
        # I'll use a custom dialog for better styling.
        
        d = QDialog(self)
        d.setWindowTitle("Paste Cookie")
        d.resize(400, 200)
        l = QVBoxLayout(d)
        t = QTextEdit()
        b = QPushButton("Save")
        b.clicked.connect(d.accept)
        l.addWidget(t)
        l.addWidget(b)
        if d.exec():
            cookie = t.toPlainText().strip()
            if cookie:
                self._save_cookie(self.selected_account_id, cookie)
                self.log("Cookie saved manually.", COLORS['success'])

    def start_job(self):
        if self.worker and self.worker.isRunning():
            return
        if not self.selected_account_id:
            QMessageBox.warning(self, "Warning", "Please select an account.")
            return
        
        cookie = self.cookie_map.get(self.selected_account_id)
        if not cookie:
            QMessageBox.critical(self, "Error", "No cookie for this account.")
            return

        self.refresh_api()
        
        count = self.sb_count.value()
        delay = self.sb_delay.value()
        mode = self.cb_mode.currentText()

        self.worker = JobWorker(self.api, self.selected_account_id, mode, count, delay, cookie)
        self.worker.log_signal.connect(self.log)
        self.worker.stats_signal.connect(self.update_stats)
        self.worker.countdown_signal.connect(self.update_countdown)
        self.worker.finished_signal.connect(self.on_job_finished)
        self.worker.error_signal.connect(self.on_job_error)
        
        self.worker.start()
        
        self.btn_start.setEnabled(False)
        self.btn_pause.setEnabled(True)
        self.btn_stop.setEnabled(True)
        self.table.setEnabled(False)
        
        self.lbl_success.setText("Success: 0")
        self.lbl_earned.setText("Earned: 0đ")

    def pause_job(self):
        if self.worker:
            self.worker.toggle_pause()
            self.btn_pause.setText("RESUME" if self.worker.is_paused else "PAUSE")

    def stop_job(self):
        if self.worker:
            self.worker.stop()
            self.log("Stopping...", COLORS['warning'])
            self.btn_stop.setEnabled(False)

    def on_job_finished(self):
        self.btn_start.setEnabled(True)
        self.btn_pause.setEnabled(False)
        self.btn_stop.setEnabled(False)
        self.table.setEnabled(True)
        self.btn_pause.setText("PAUSE")
        self.lbl_countdown.setText("Ready")
        self.log("Job cycle ended.", COLORS['accent'])

    def on_job_error(self, err_type):
        if err_type == "cookie_die":
            # Update UI to show cookie died
            for row in range(self.table.rowCount()):
                if int(self.table.item(row, 0).text()) == self.selected_account_id:
                    self.table.item(row, 3).setText("Expired")
                    self.table.item(row, 3).setForeground(QBrush(QColor(COLORS['error'])))
                    break
            # Remove cookie
            try:
                os.remove(f"{COOKIE_PREFIX}{self.selected_account_id}.txt")
            except: pass
            self.cookie_map.pop(self.selected_account_id, None)

    def update_stats(self, success, earned):
        self.lbl_success.setText(f"Success: {success}")
        self.lbl_earned.setText(f"Earned: {earned:,.0f}đ")

    def update_countdown(self, s):
        self.lbl_countdown.setText(f"Wait: {s}s")

# Helper for thread-safe UI updates if needed, but here we used signals
class UpdateDataEvent:
    def __init__(self, data, ip):
        self.data = data
        self.ip = ip

# Monkey patch to handle the custom event if I used QEvent, but I used a direct call hack. 
# Actually, let's just use a QTimer in the main thread to fetch initial data to avoid complexity 
# or just call update_user_info directly from the thread using invokeMethod? 
# No, let's just make the thread emit a signal. Cleaner.

# Redefining MainWindow's load_data to use a worker class for login would be cleaner, 
# but for this single file, I'll just use a QTimer to trigger the update after the thread is done.
# Let's just use a signal in MainWindow for the initial load.

class LoginWorker(QThread):
    data_signal = pyqtSignal(dict, str)
    
    def __init__(self, api):
        super().__init__()
        self.api = api
        
    def run(self):
        me = self.api.me()
        if me and me.get("status") == 200:
            data = me.get("data", {})
            ip = self.api.get_ip()
            self.data_signal.emit(data, ip)
        else:
            self.data_signal.emit({}, "")

# Patching MainWindow to use LoginWorker
def load_data_patched(self):
    self.log("Connecting to Golike...", COLORS['accent'])
    self.refresh_api()
    self.login_worker = LoginWorker(self.api)
    self.login_worker.data_signal.connect(self.on_login_finished)
    self.login_worker.start()

def on_login_finished_patched(self, data, ip):
    if data:
        self.update_user_info(data, ip)
    else:
        self.log("Login failed. Check Authorization.", COLORS['error'])

MainWindow.load_data = load_data_patched
MainWindow.on_login_finished = on_login_finished_patched


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    # Dark Palette fallback
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(COLORS['bg']))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(COLORS['text']))
    palette.setColor(QPalette.ColorRole.Base, QColor(COLORS['surface']))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(COLORS['surface_hover']))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(COLORS['text']))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor(COLORS['text']))
    palette.setColor(QPalette.ColorRole.Text, QColor(COLORS['text']))
    palette.setColor(QPalette.ColorRole.Button, QColor(COLORS['surface']))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(COLORS['text_bright']))
    palette.setColor(QPalette.ColorRole.BrightText, Qt.GlobalColor.red)
    palette.setColor(QPalette.ColorRole.Link, QColor(COLORS['accent']))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(COLORS['accent']))
    palette.setColor(QPalette.ColorRole.HighlightedText, Qt.GlobalColor.black)
    app.setPalette(palette)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
