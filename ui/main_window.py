import os
import sys
import json
import pandas as pd
from datetime import datetime

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QLabel, QTableWidget, QTableWidgetItem, QPushButton, QCheckBox,
    QDoubleSpinBox, QSpinBox, QFormLayout, QGroupBox, QFileDialog,
    QLineEdit, QComboBox, QHeaderView, QMessageBox, QFrame,
    QSplitter, QScrollArea, QProgressBar
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QIcon, QPixmap

# Matplotlib integration
import matplotlib
matplotlib.use('QtAgg')
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

# Backend imports
from backend.settings.config import load_config, save_config
from backend.history.database.db_manager import get_history_dataframe, clear_db_history, get_dashboard_statistics
from backend.utils.pdf_report import export_history_to_pdf, export_case_to_pdf

# Set up Workspace directory path
WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class MplCanvas(FigureCanvas):
    """
    Standard canvas for embedding Matplotlib charts in Qt layout.
    """
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi, facecolor='#0F172A')
        self.axes = fig.add_subplot(111)
        # Apply style attributes
        self.axes.set_facecolor('#0F172A')
        self.axes.tick_params(colors='#94A3B8')
        self.axes.spines['bottom'].set_color('#1E293B')
        self.axes.spines['top'].set_color('#1E293B')
        self.axes.spines['left'].set_color('#1E293B')
        self.axes.spines['right'].set_color('#1E293B')
        super().__init__(fig)

class MainWindow(QMainWindow):
    """
    Dashboard control center for real-time monitoring and statistics.
    """
    def __init__(self, start_callback=None, stop_callback=None):
        super().__init__()
        self.setWindowTitle("DeepShield AI - Local Monitor Dashboard")
        self.resize(950, 700)
        
        self.start_callback = start_callback
        self.stop_callback = stop_callback
        self.config = load_config()
        
        self.current_selected_row = None
        self.init_ui()
        
        # Load initially
        self.refresh_data()
        
        # Data refresh timer (updates every 4 seconds)
        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.refresh_data)
        self.refresh_timer.start(4000)

    def init_ui(self):
        # App stylesheet definition
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0B0F19;
            }
            QTabWidget::pane {
                border: 1px solid #1E293B;
                background-color: #0F172A;
                border-radius: 8px;
            }
            QTabBar::tab {
                background-color: #1E293B;
                color: #94A3B8;
                padding: 10px 20px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #0F172A;
                color: #FFFFFF;
                border-bottom: 2px solid #2563EB;
            }
            QLabel {
                color: #F1F5F9;
            }
            QTableWidget {
                background-color: #0B0F19;
                color: #E2E8F0;
                gridline-color: #1E293B;
                border: 1px solid #1E293B;
            }
            QHeaderView::section {
                background-color: #1E293B;
                color: #FFFFFF;
                padding: 6px;
                border: 1px solid #0B0F19;
            }
            QPushButton {
                background-color: #2563EB;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3B82F6;
            }
            QPushButton:pressed {
                background-color: #1D4ED8;
            }
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
                background-color: #1E293B;
                color: white;
                border: 1px solid #334155;
                padding: 6px;
                border-radius: 4px;
            }
        """)
        
        main_widget = QWidget(self)
        self.setCentralWidget(main_widget)
        
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # Header layout
        header_layout = QHBoxLayout()
        self.lbl_title = QLabel("🛡️ DeepShield AI Dashboard", self)
        self.lbl_title.setFont(QFont("Outfit", 18, QFont.Bold))
        
        self.btn_toggle = QPushButton("Pause Monitoring", self)
        self.btn_toggle.clicked.connect(self.toggle_monitoring)
        self.monitoring_active = True
        
        header_layout.addWidget(self.lbl_title)
        header_layout.addStretch()
        header_layout.addWidget(self.btn_toggle)
        main_layout.addLayout(header_layout)
        
        # Statistics Summary Panel
        self.stats_layout = QHBoxLayout()
        main_layout.addLayout(self.stats_layout)
        
        self.card_scanned = self.create_stat_card("Total Captured", "0", "#3B82F6")
        self.card_real = self.create_stat_card("Authentic (Real)", "0", "#10B981")
        self.card_fake = self.create_stat_card("Manipulations (Fake)", "0", "#EF4444")
        self.stats_layout.addWidget(self.card_scanned)
        self.stats_layout.addWidget(self.card_real)
        self.stats_layout.addWidget(self.card_fake)
        
        # Tab Container
        self.tabs = QTabWidget(self)
        main_layout.addWidget(self.tabs)
        
        # Tab 1: Live Analytics (Graphs)
        self.tab_analytics = QWidget()
        self.setup_analytics_tab()
        self.tabs.addTab(self.tab_analytics, "📊 Live Analytics")
        
        # Tab 2: Logs Table
        self.tab_logs = QWidget()
        self.setup_logs_tab()
        self.tabs.addTab(self.tab_logs, "🔎 Case Investigator Hub")
        
        # Tab 3: Config/Settings
        self.tab_settings = QWidget()
        self.setup_settings_tab()
        self.tabs.addTab(self.tab_settings, "⚙️ Settings Panel")

    def create_stat_card(self, label, value, color_hex):
        card = QFrame(self)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #0F172A;
                border: 1px solid #1E293B;
                border-radius: 8px;
                padding: 10px;
            }}
        """)
        layout = QVBoxLayout(card)
        lbl_label = QLabel(label, card)
        lbl_label.setFont(QFont("Outfit", 9, QFont.Bold))
        lbl_label.setStyleSheet("color: #94A3B8; text-transform: uppercase;")
        
        lbl_val = QLabel(value, card)
        lbl_val.setFont(QFont("Outfit", 16, QFont.Bold))
        lbl_val.setStyleSheet(f"color: {color_hex};")
        
        layout.addWidget(lbl_label)
        layout.addWidget(lbl_val)
        return card

    def update_stat_card(self, card, value):
        labels = card.findChildren(QLabel)
        if len(labels) >= 2:
            labels[1].setText(str(value))

    def setup_analytics_tab(self):
        layout = QHBoxLayout(self.tab_analytics)
        
        # Left Graph: Ratio Pie
        self.canvas_ratio = MplCanvas(self.tab_analytics, width=4, height=4)
        layout.addWidget(self.canvas_ratio)
        
        # Right Graph: App Histogram
        self.canvas_apps = MplCanvas(self.tab_analytics, width=4, height=4)
        layout.addWidget(self.canvas_apps)

    def setup_logs_tab(self):
        layout = QVBoxLayout(self.tab_logs)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Filters Header
        filter_layout = QHBoxLayout()
        self.txt_search = QLineEdit(self)
        self.txt_search.setClearButtonEnabled(True)
        self.txt_search.setPlaceholderText("Search cases by app name...")
        self.txt_search.textChanged.connect(self.filter_logs)
        
        self.cmb_verdict_filter = QComboBox(self)
        self.cmb_verdict_filter.addItems(["All Cases", "Real Only", "Fake Only"])
        self.cmb_verdict_filter.currentIndexChanged.connect(self.filter_logs)
        
        self.btn_export_history = QPushButton("📄 Export Audit PDF", self)
        self.btn_export_history.clicked.connect(self.export_pdf)
        self.btn_export_history.setStyleSheet("background-color: #1E293B; border: 1px solid #334155;")
        
        self.btn_clear = QPushButton("🗑️ Clear All Cases", self)
        self.btn_clear.clicked.connect(self.clear_logs)
        self.btn_clear.setStyleSheet("background-color: #991B1B;")
        
        filter_layout.addWidget(self.txt_search)
        filter_layout.addWidget(self.cmb_verdict_filter)
        filter_layout.addWidget(self.btn_export_history)
        filter_layout.addWidget(self.btn_clear)
        layout.addLayout(filter_layout)
        
        # Splitter dividing registry table and detailed evidence viewer
        self.splitter = QSplitter(Qt.Horizontal, self.tab_logs)
        layout.addWidget(self.splitter)
        
        # Left panel: QTableWidget registry
        self.table = QTableWidget(self.splitter)
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Case ID", "Timestamp", "Application", "Verdict", "Trust Score"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.table.itemSelectionChanged.connect(self.on_case_selected)
        self.splitter.addWidget(self.table)
        
        # Right panel: Scrollable detailed evidence viewer
        self.scroll_area = QScrollArea(self.splitter)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QScrollArea { border: 1px solid #1E293B; background-color: #0F172A; }")
        self.splitter.addWidget(self.scroll_area)
        
        self.detail_widget = QWidget()
        self.scroll_area.setWidget(self.detail_widget)
        
        self.detail_layout = QVBoxLayout(self.detail_widget)
        self.detail_layout.setContentsMargins(15, 15, 15, 15)
        self.detail_layout.setSpacing(12)
        
        # Placeholder text when nothing is selected
        self.lbl_placeholder = QLabel("Select a case from the registry table on the left to examine detailed evidence, Grad-CAM overlays, and AI diagnostic checklists.", self.detail_widget)
        self.lbl_placeholder.setWordWrap(True)
        self.lbl_placeholder.setFont(QFont("Outfit", 10, QFont.Medium))
        self.lbl_placeholder.setStyleSheet("color: #64748B; font-style: italic; qproperty-alignment: AlignCenter;")
        self.detail_layout.addWidget(self.lbl_placeholder)
        
        # Build Detailed Evidence widgets structure
        self.detail_container = QWidget(self.detail_widget)
        self.detail_container_layout = QVBoxLayout(self.detail_container)
        self.detail_container_layout.setContentsMargins(0, 0, 0, 0)
        self.detail_container_layout.setSpacing(10)
        
        # Title/Header
        self.lbl_case_header = QLabel("Case Evidence Info", self.detail_container)
        self.lbl_case_header.setFont(QFont("Outfit", 14, QFont.Bold))
        self.lbl_case_header.setStyleSheet("color: #60A5FA;")
        self.detail_container_layout.addWidget(self.lbl_case_header)
        
        # Metadata Card
        self.lbl_case_meta = QLabel("Timestamp & details", self.detail_container)
        self.lbl_case_meta.setFont(QFont("Outfit", 9.5))
        self.lbl_case_meta.setStyleSheet("color: #94A3B8; background-color: #1E293B; padding: 10px; border-radius: 6px;")
        self.lbl_case_meta.setWordWrap(True)
        self.detail_container_layout.addWidget(self.lbl_case_meta)
        
        # Side-by-side images container
        self.img_frame = QFrame(self.detail_container)
        img_h_layout = QHBoxLayout(self.img_frame)
        img_h_layout.setContentsMargins(0, 5, 0, 5)
        img_h_layout.setSpacing(10)
        
        # Left Image: Original face crop
        v_box_left = QVBoxLayout()
        lbl_face_title = QLabel("Original Face Crop", self.img_frame)
        lbl_face_title.setFont(QFont("Outfit", 8.5, QFont.Bold))
        lbl_face_title.setAlignment(Qt.AlignCenter)
        self.lbl_face_image = QLabel(self.img_frame)
        self.lbl_face_image.setFixedSize(140, 140)
        self.lbl_face_image.setScaledContents(True)
        self.lbl_face_image.setStyleSheet("border: 1px solid #334155; border-radius: 4px; background-color: #0B0F19;")
        v_box_left.addWidget(lbl_face_title)
        v_box_left.addWidget(self.lbl_face_image)
        
        # Right Image: Grad-CAM overlay
        v_box_right = QVBoxLayout()
        lbl_heat_title = QLabel("Grad-CAM Explainability", self.img_frame)
        lbl_heat_title.setFont(QFont("Outfit", 8.5, QFont.Bold))
        lbl_heat_title.setStyleSheet("color: #60A5FA;")
        lbl_heat_title.setAlignment(Qt.AlignCenter)
        self.lbl_heat_image = QLabel(self.img_frame)
        self.lbl_heat_image.setFixedSize(140, 140)
        self.lbl_heat_image.setScaledContents(True)
        self.lbl_heat_image.setStyleSheet("border: 1px solid #334155; border-radius: 4px; background-color: #0B0F19;")
        v_box_right.addWidget(lbl_heat_title)
        v_box_right.addWidget(self.lbl_heat_image)
        
        img_h_layout.addLayout(v_box_left)
        img_h_layout.addLayout(v_box_right)
        self.detail_container_layout.addWidget(self.img_frame)
        
        # Trust Score Gauge
        self.lbl_score_text = QLabel("Trust Score: 0/100", self.detail_container)
        self.lbl_score_text.setFont(QFont("Outfit", 11, QFont.Bold))
        self.progress_trust = QProgressBar(self.detail_container)
        self.progress_trust.setMaximum(100)
        self.progress_trust.setTextVisible(False)
        self.progress_trust.setFixedHeight(12)
        self.progress_trust.setStyleSheet("""
            QProgressBar {
                border: 1px solid #334155;
                border-radius: 6px;
                background-color: #1E293B;
            }
            QProgressBar::chunk {
                border-radius: 5px;
            }
        """)
        self.detail_container_layout.addWidget(self.lbl_score_text)
        self.detail_container_layout.addWidget(self.progress_trust)
        
        # Checklist boxes group
        self.checks_group = QGroupBox("AI Checklist Analysis Checkpoints", self.detail_container)
        self.checks_group.setStyleSheet("QGroupBox { color: #3B82F6; font-weight: bold; border: 1px solid #1E293B; border-radius: 6px; padding-top: 15px; margin-top: 5px; }")
        self.checks_layout = QVBoxLayout(self.checks_group)
        self.checks_layout.setSpacing(4)
        
        self.lbl_check_face = QLabel("Face features natural", self.checks_group)
        self.lbl_check_light = QLabel("Lighting consistent", self.checks_group)
        self.lbl_check_texture = QLabel("Skin textures natural", self.checks_group)
        self.lbl_check_eye = QLabel("Eye alignment optical symmetry", self.checks_group)
        self.lbl_check_blend = QLabel("Borders & boundaries consistent", self.checks_group)
        self.lbl_check_compress = QLabel("Minimal blockiness artifacts", self.checks_group)
        
        for lbl in [self.lbl_check_face, self.lbl_check_light, self.lbl_check_texture, self.lbl_check_eye, self.lbl_check_blend, self.lbl_check_compress]:
            lbl.setFont(QFont("Outfit", 9.5))
            self.checks_layout.addWidget(lbl)
            
        self.detail_container_layout.addWidget(self.checks_group)
        
        # Recommendations
        self.lbl_notes = QLabel("Forensic analysis recommendation notes...", self.detail_container)
        self.lbl_notes.setFont(QFont("Outfit", 9.5))
        self.lbl_notes.setWordWrap(True)
        self.lbl_notes.setStyleSheet("color: #CBD5E1; font-style: italic; background-color: rgba(30,41,59,0.3); padding: 10px; border-radius: 6px;")
        self.detail_container_layout.addWidget(self.lbl_notes)
        
        # Action layout
        btn_action_layout = QHBoxLayout()
        self.btn_export_case = QPushButton("📄 Print Case Evidence PDF", self.detail_container)
        self.btn_export_case.clicked.connect(self.export_selected_case_pdf)
        btn_action_layout.addStretch()
        btn_action_layout.addWidget(self.btn_export_case)
        self.detail_container_layout.addLayout(btn_action_layout)
        
        self.detail_layout.addWidget(self.detail_container)
        self.detail_container.hide()
        
        self.splitter.setSizes([400, 500])

    def setup_settings_tab(self):
        layout = QVBoxLayout(self.tab_settings)
        layout.setContentsMargins(20, 20, 20, 20)
        
        group = QGroupBox("Monitoring Preferences", self.tab_settings)
        group.setStyleSheet("QGroupBox { font-weight: bold; color: white; border: 1px solid #1E293B; border-radius: 8px; margin-top: 10px; padding-top: 15px; }")
        
        form = QFormLayout(group)
        
        # Capture Interval Spin
        self.spin_interval = QDoubleSpinBox(group)
        self.spin_interval.setRange(0.2, 10.0)
        self.spin_interval.setSingleStep(0.5)
        self.spin_interval.setValue(self.config['capture_interval'])
        form.addRow("Screen Capture Interval (seconds):", self.spin_interval)
        
        # Confidence threshold
        self.spin_threshold = QDoubleSpinBox(group)
        self.spin_threshold.setRange(10.0, 99.0)
        self.spin_threshold.setValue(self.config['confidence_threshold'])
        form.addRow("Classifier Alert Threshold (%):", self.spin_threshold)
        
        # Checkbox notification
        self.chk_notify = QCheckBox(group)
        self.chk_notify.setChecked(self.config['enable_notifications'])
        form.addRow("Enable Desktop Banner Alerts:", self.chk_notify)
        
        # Dark mode setting
        self.chk_dark = QCheckBox(group)
        self.chk_dark.setChecked(self.config['dark_mode'])
        form.addRow("Dashboard Dark Mode Theme:", self.chk_dark)
        
        # Log days retention
        self.spin_retention = QSpinBox(group)
        self.spin_retention.setRange(1, 365)
        self.spin_retention.setValue(self.config['screenshot_retention_days'])
        form.addRow("Auto-delete screenshots after (days):", self.spin_retention)
        
        layout.addWidget(group)
        
        # Save Button
        self.btn_save_config = QPushButton("Save Settings Configurations", self)
        self.btn_save_config.clicked.connect(self.save_settings)
        layout.addWidget(self.btn_save_config)
        layout.addStretch()

    def toggle_monitoring(self):
        if self.monitoring_active:
            self.monitoring_active = False
            self.btn_toggle.setText("Resume Monitoring")
            self.btn_toggle.setStyleSheet("background-color: #059669;")
            if self.stop_callback:
                self.stop_callback()
        else:
            self.monitoring_active = True
            self.btn_toggle.setText("Pause Monitoring")
            self.btn_toggle.setStyleSheet("background-color: #2563EB;")
            if self.start_callback:
                self.start_callback()

    def save_settings(self):
        self.config['capture_interval'] = self.spin_interval.value()
        self.config['confidence_threshold'] = self.spin_threshold.value()
        self.config['enable_notifications'] = self.chk_notify.isChecked()
        self.config['dark_mode'] = self.chk_dark.isChecked()
        self.config['screenshot_retention_days'] = self.spin_retention.value()
        
        if save_config(self.config):
            QMessageBox.information(self, "Settings Saved", "System monitoring configurations updated successfully!")
            if self.start_callback and self.monitoring_active:
                self.start_callback()
        else:
            QMessageBox.critical(self, "Error", "Failed to update config.json parameters.")

    def refresh_data(self):
        stats = get_dashboard_statistics()
        
        # Update cards
        self.update_stat_card(self.card_scanned, stats['total_scanned'])
        self.update_stat_card(self.card_real, stats['total_real'])
        self.update_stat_card(self.card_fake, stats['total_fake'])
        
        # Load DB rows
        df = get_history_dataframe()
        
        # Update Charts
        self.plot_ratio_chart(stats)
        self.plot_apps_chart(stats)
        
        # Update logs list
        self.populate_logs_table(df)

    def plot_ratio_chart(self, stats):
        self.canvas_ratio.axes.clear()
        
        labels = ['Authentic', 'Deepfakes']
        sizes = [stats['total_real'], stats['total_fake']]
        colors = ['#10B981', '#EF4444']
        
        if sum(sizes) == 0:
            sizes = [1, 0]
            labels = ['No Data Detected', '']
            colors = ['#4B5563', '#4B5563']
            
        self.canvas_ratio.axes.pie(
            sizes, 
            labels=labels, 
            colors=colors, 
            autopct=lambda p: '{:.1f}%'.format(p) if p > 0 else '',
            textprops={'color': '#F1F5F9', 'fontsize': 9},
            startangle=90
        )
        self.canvas_ratio.axes.set_title("Threat Verdict Distribution", fontsize=11, color='#FFFFFF', weight='bold')
        self.canvas_ratio.draw()

    def plot_apps_chart(self, stats):
        self.canvas_apps.axes.clear()
        
        top_apps = stats['top_apps']
        if not top_apps:
            apps = ['No Detections Logged']
            counts = [0]
        else:
            apps = [app[0][:15] for app in top_apps]
            counts = [app[1] for app in top_apps]
            
        y_pos = range(len(apps))
        self.canvas_apps.axes.barh(y_pos, counts, align='center', color='#3B82F6', edgecolor='#1E3A8A')
        self.canvas_apps.axes.set_yticks(y_pos)
        self.canvas_apps.axes.set_yticklabels(apps, color='#94A3B8')
        self.canvas_apps.axes.invert_yaxis()
        self.canvas_apps.axes.set_xlabel('Scan Count', color='#94A3B8')
        self.canvas_apps.axes.set_title("Scans by Application Target", fontsize=11, color='#FFFFFF', weight='bold')
        self.canvas_apps.draw()

    def populate_logs_table(self, df):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)
        
        search_txt = self.txt_search.text().lower()
        filter_type = self.cmb_verdict_filter.currentText()
        
        filtered_df = df
        if search_txt:
            filtered_df = filtered_df[filtered_df['app_name'].str.lower().str.contains(search_txt)]
            
        if filter_type == "Real Only":
            filtered_df = filtered_df[filtered_df['verdict'] == 'Real']
        elif filter_type == "Fake Only":
            filtered_df = filtered_df[filtered_df['verdict'] == 'Fake']
            
        self.table.setRowCount(len(filtered_df))
        
        for row_idx, row in filtered_df.reset_index(drop=True).iterrows():
            item_case = QTableWidgetItem(str(row['case_id']))
            item_time = QTableWidgetItem(str(row['timestamp']))
            item_app = QTableWidgetItem(str(row['app_name']))
            
            verdict = str(row['verdict'])
            item_verdict = QTableWidgetItem(verdict)
            if verdict == "Fake":
                item_verdict.setForeground(Qt.red)
            else:
                item_verdict.setForeground(Qt.green)
                
            item_score = QTableWidgetItem(f"{row['trust_score']}/100")
            
            self.table.setItem(row_idx, 0, item_case)
            self.table.setItem(row_idx, 1, item_time)
            self.table.setItem(row_idx, 2, item_app)
            self.table.setItem(row_idx, 3, item_verdict)
            self.table.setItem(row_idx, 4, item_score)
            
        self.table.setSortingEnabled(True)

    def filter_logs(self):
        df = get_history_dataframe()
        self.populate_logs_table(df)

    def on_case_selected(self):
        selected_ranges = self.table.selectedRanges()
        if not selected_ranges:
            self.lbl_placeholder.show()
            self.detail_container.hide()
            self.current_selected_row = None
            return
            
        row_idx = selected_ranges[0].topRow()
        case_id = self.table.item(row_idx, 0).text()
        
        # Fetch case data from database dataframe
        df = get_history_dataframe()
        matches = df[df['case_id'] == case_id]
        if matches.empty:
            return
            
        row = matches.iloc[0]
        self.current_selected_row = row
        
        self.lbl_placeholder.hide()
        self.detail_container.show()
        
        verdict = str(row['verdict']).upper()
        self.lbl_case_header.setText(f"💼 {row['case_id']} - {verdict}")
        
        # Style verdict color
        if verdict == "FAKE":
            self.lbl_case_header.setStyleSheet("color: #EF4444; font-weight: bold; font-size: 16px;")
            self.progress_trust.setStyleSheet("""
                QProgressBar { border: 1px solid #334155; border-radius: 6px; background-color: #1E293B; }
                QProgressBar::chunk { background-color: #EF4444; border-radius: 5px; }
            """)
        else:
            self.lbl_case_header.setStyleSheet("color: #10B981; font-weight: bold; font-size: 16px;")
            self.progress_trust.setStyleSheet("""
                QProgressBar { border: 1px solid #334155; border-radius: 6px; background-color: #1E293B; }
                QProgressBar::chunk { background-color: #10B981; border-radius: 5px; }
            """)
            
        self.lbl_case_meta.setText(
            f"<b>Incident Logged:</b> {row['timestamp']}<br/>"
            f"<b>Process Name:</b> {row['app_name']}<br/>"
            f"<b>Window Title:</b> {row['window_title']}<br/>"
            f"<b>Inference Latency:</b> {row['processing_time']:.4f} seconds"
        )
        
        # Load cropped face and Grad-CAM heatmap
        scr_path = row['screenshot_path']
        images_loaded = False
        if scr_path:
            abs_scr_dir = os.path.join(WORKSPACE_DIR, scr_path)
            face_path = os.path.join(abs_scr_dir, 'face.png')
            heat_path = os.path.join(abs_scr_dir, 'heatmap.png')
            
            if os.path.exists(face_path):
                self.lbl_face_image.setPixmap(QPixmap(face_path))
                images_loaded = True
            if os.path.exists(heat_path):
                self.lbl_heat_image.setPixmap(QPixmap(heat_path))
                
        if not images_loaded:
            self.lbl_face_image.setPixmap(QPixmap())
            self.lbl_heat_image.setPixmap(QPixmap())
            
        # Update trust score progress bar
        trust = int(row['trust_score'])
        self.lbl_score_text.setText(f"AI Trust Score: {trust}/100")
        self.progress_trust.setValue(trust)
        
        # Decode and render Checklist
        checks = {}
        try:
            checks = json.loads(row['checks_json'])
        except Exception:
            pass
            
        def set_check_label(lbl, text, val):
            if val:
                lbl.setText(f"✔ {text}")
                lbl.setStyleSheet("color: #34D399; font-weight: bold;")
            else:
                lbl.setText(f"⚠ {text}")
                lbl.setStyleSheet("color: #F87171;")
                
        set_check_label(self.lbl_check_face, "Face features appear natural", checks.get('natural_face', True))
        set_check_label(self.lbl_check_light, "Lighting is optically consistent", checks.get('lighting_consistent', True))
        set_check_label(self.lbl_check_texture, "Skin textures appear natural", checks.get('texture_natural', True))
        set_check_label(self.lbl_check_eye, "Corneal reflections show optical symmetry", checks.get('eye_consistent', True))
        set_check_label(self.lbl_check_blend, "Hair and borders are blended naturally", checks.get('blending_natural', True))
        set_check_label(self.lbl_check_compress, "Quantization compression artifacts absent", checks.get('compression_minimal', True))
        
        # Recommendations notes
        if verdict == "FAKE":
            rec_text = (
                "<b>Case Recommendation: Likely Fake.</b><br/>"
                "The target face has been flagged with significant frequency anomalies and spatial blending edge mismatches. "
                "The Grad-CAM heatmaps highlight structural gradients that are characteristic of generative networks."
            )
        else:
            rec_text = (
                "<b>Case Recommendation: Authentic.</b><br/>"
                "The subject face exhibits normal physiological texture gradients, consistent light vector projections, "
                "and optical symmetry. Recommended actions: None."
            )
        self.lbl_notes.setText(rec_text)

    def export_selected_case_pdf(self):
        if self.current_selected_row is None:
            return
            
        row = self.current_selected_row
        path, _ = QFileDialog.getSaveFileName(
            self, 
            f"Save Case {row['case_id']} Evidence PDF", 
            f"DeepShield_{row['case_id']}_report.pdf", 
            "PDF Files (*.pdf)"
        )
        if path:
            try:
                export_case_to_pdf(row, path)
                QMessageBox.information(self, "Export Success", f"Case Evidence file generated successfully at:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Failed to generate Case PDF:\n{e}")

    def export_csv(self):
        df = get_history_dataframe()
        if df.empty:
            QMessageBox.warning(self, "Export Failed", "There are no logged detection records to export.")
            return
            
        path, _ = QFileDialog.getSaveFileName(self, "Save CSV Logs", "", "CSV Files (*.csv)")
        if path:
            try:
                df.to_csv(path, index=False)
                QMessageBox.information(self, "Export Success", f"Database logs saved successfully to:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Failed to save CSV file:\n{e}")

    def export_pdf(self):
        df = get_history_dataframe()
        if df.empty:
            QMessageBox.warning(self, "Export Failed", "There are no logged detection records to export.")
            return
            
        path, _ = QFileDialog.getSaveFileName(self, "Save PDF Forensic Audit", "", "PDF Files (*.pdf)")
        if path:
            try:
                export_history_to_pdf(df, path)
                QMessageBox.information(self, "Export Success", f"Forensic audit report compiled and saved to:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Failed to generate PDF ReportLab document:\n{e}")

    def clear_logs(self):
        reply = QMessageBox.question(
            self, "Clear Logs Confirmation",
            "Are you sure you want to permanently delete all logged detection statistics from the SQLite database?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            clear_db_history()
            self.refresh_data()
            self.lbl_placeholder.show()
            self.detail_container.hide()
            self.current_selected_row = None
            QMessageBox.information(self, "Database Cleared", "Local activity history logs deleted successfully.")
            
    def closeEvent(self, event):
        """
        Interprets close action as hiding to tray icon rather than termination.
        """
        if self.monitoring_active:
            event.ignore()
            self.hide()
            print("Dashboard window minimized to system tray.")
        else:
            event.accept()
