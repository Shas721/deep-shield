import io
from PySide6.QtWidgets import QDialog, QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QProgressBar, QFrame
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QImage, QFont

def pil_to_pixmap(pil_img):
    """
    Converts a PIL Image to a PySide6 QPixmap safely.
    """
    try:
        buffer = io.BytesIO()
        pil_img.save(buffer, format="PNG")
        qimg = QImage.fromData(buffer.getvalue())
        return QPixmap.fromImage(qimg)
    except Exception as e:
        print(f"Error converting PIL to QPixmap: {e}")
        return QPixmap()

class GradCamViewer(QDialog):
    """
    Pop-up dialog demonstrating Grad-CAM heatmap explanations when a deepfake is detected.
    """
    def __init__(self, original_face, gradcam_face, app_name, confidence, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🛡️ DeepShield AI - Forensic Alert")
        self.setWindowFlags(Qt.Window | Qt.WindowStaysOnTopHint | Qt.CustomizeWindowHint | Qt.WindowTitleHint)
        self.resize(540, 360)
        
        self.original_face = original_face
        self.gradcam_face = gradcam_face
        self.app_name = app_name
        self.confidence = confidence
        
        self.init_ui()
        
    def init_ui(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #0F172A;
                color: #F1F5F9;
            }
            QLabel {
                color: #E2E8F0;
            }
            QPushButton {
                background-color: #2563EB;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3B82F6;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Heading Alert Card
        alert_frame = QFrame(self)
        alert_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(239, 68, 68, 0.1);
                border: 1px solid rgba(239, 68, 68, 0.3);
                border-radius: 8px;
                padding: 10px;
            }
        """)
        alert_layout = QVBoxLayout(alert_frame)
        alert_layout.setContentsMargins(10, 10, 10, 10)
        
        lbl_alert_title = QLabel("⚠️ POSSIBLE DEEPFAKE DETECTED", alert_frame)
        lbl_alert_title.setFont(QFont("Outfit", 12, QFont.Bold))
        lbl_alert_title.setStyleSheet("color: #EF4444; border: none;")
        
        lbl_alert_desc = QLabel(f"Active application target: {self.app_name}", alert_frame)
        lbl_alert_desc.setFont(QFont("Outfit", 9))
        lbl_alert_desc.setStyleSheet("color: #F87171; border: none;")
        
        alert_layout.addWidget(lbl_alert_title)
        alert_layout.addWidget(lbl_alert_desc)
        layout.addWidget(alert_frame)
        
        # Side by Side Images
        img_layout = QHBoxLayout()
        
        # Left: Original Crop
        orig_box = QVBoxLayout()
        lbl_orig_tag = QLabel("Original Face Crop")
        lbl_orig_tag.setFont(QFont("Outfit", 9, QFont.Bold))
        lbl_orig_tag.setAlignment(Qt.AlignCenter)
        
        self.lbl_orig_img = QLabel()
        self.lbl_orig_img.setFixedSize(180, 180)
        self.lbl_orig_img.setScaledContents(True)
        self.lbl_orig_img.setPixmap(pil_to_pixmap(self.original_face))
        self.lbl_orig_img.setStyleSheet("border: 1px solid #334155; border-radius: 6px;")
        
        orig_box.addWidget(lbl_orig_tag)
        orig_box.addWidget(self.lbl_orig_img)
        
        # Right: Heatmap Crop
        heat_box = QVBoxLayout()
        lbl_heat_tag = QLabel("Grad-CAM Explainability Heatmap")
        lbl_heat_tag.setFont(QFont("Outfit", 9, QFont.Bold))
        lbl_heat_tag.setAlignment(Qt.AlignCenter)
        lbl_heat_tag.setStyleSheet("color: #60A5FA;")
        
        self.lbl_heat_img = QLabel()
        self.lbl_heat_img.setFixedSize(180, 180)
        self.lbl_heat_img.setScaledContents(True)
        self.lbl_heat_img.setPixmap(pil_to_pixmap(self.gradcam_face))
        self.lbl_heat_img.setStyleSheet("border: 1px solid #334155; border-radius: 6px;")
        
        heat_box.addWidget(lbl_heat_tag)
        heat_box.addWidget(self.lbl_heat_img)
        
        img_layout.addLayout(orig_box)
        img_layout.addLayout(heat_box)
        layout.addLayout(img_layout)
        
        # Confidence Metrics Indicator
        metrics_layout = QVBoxLayout()
        lbl_conf_text = QLabel(f"Manipulation Threat Score: {self.confidence:.2f}%")
        lbl_conf_text.setFont(QFont("Outfit", 9, QFont.Bold))
        
        progress = QProgressBar(self)
        progress.setMaximum(100)
        progress.setValue(int(self.confidence))
        progress.setTextVisible(False)
        progress.setStyleSheet("""
            QProgressBar {
                border: 1px solid #334155;
                border-radius: 4px;
                background-color: #1E293B;
                height: 12px;
            }
            QProgressBar::chunk {
                background-color: #EF4444;
                border-radius: 3px;
            }
        """)
        
        metrics_layout.addWidget(lbl_conf_text)
        metrics_layout.addWidget(progress)
        layout.addLayout(metrics_layout)
        
        # Footer Explanation info
        lbl_footer_info = QLabel("Red contours in the heatmap highlight regions with anomalous frequency distributions or blending anomalies.")
        lbl_footer_info.setFont(QFont("Outfit", 8, QFont.Medium))
        lbl_footer_info.setStyleSheet("color: #64748B; font-style: italic;")
        lbl_footer_info.setWordWrap(True)
        layout.addWidget(lbl_footer_info)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_dismiss = QPushButton("Dismiss Warning")
        btn_dismiss.setStyleSheet("""
            QPushButton {
                background-color: #1E293B;
                border: 1px solid #334155;
            }
            QPushButton:hover {
                background-color: #334155;
            }
        """)
        btn_dismiss.clicked.connect(self.accept)
        
        btn_layout.addStretch()
        btn_layout.addWidget(btn_dismiss)
        layout.addLayout(btn_layout)
