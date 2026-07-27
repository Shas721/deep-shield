from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QFrame, QGraphicsDropShadowEffect
from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QColor, QFont

class FloatingWidget(QWidget):
    """
    Transparent, frameless, and draggable floating widget showing real-time monitor status.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Frameless, Always on Top, Tool-window (so it does not show in taskbar if possible)
        self.setWindowFlags(
            Qt.Window | 
            Qt.FramelessWindowHint | 
            Qt.WindowStaysOnTopHint | 
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowOpacity(0.92)
        
        self.drag_position = QPoint()
        self.init_ui()
        
    def init_ui(self):
        # Main Layout container
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        # Styled Frame
        self.frame = QFrame(self)
        self.frame.setObjectName("MainFrame")
        self.frame.setFrameShape(QFrame.StyledPanel)
        
        # Stylesheet representing midnight glassmorphic widget
        self.update_style(is_alert=False)
        
        # Add soft glow drop shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 160))
        shadow.setOffset(0, 5)
        self.frame.setGraphicsEffect(shadow)
        
        # Sub layouts
        frame_layout = QVBoxLayout(self.frame)
        frame_layout.setContentsMargins(15, 12, 15, 12)
        frame_layout.setSpacing(6)
        
        # Header Label (Draggable handle)
        header_font = QFont("Outfit", 10, QFont.Bold)
        self.lbl_title = QLabel("🛡️ DEEPSHIELD AI", self.frame)
        self.lbl_title.setFont(header_font)
        self.lbl_title.setStyleSheet("color: #60A5FA;")
        
        # Dynamic Info Labels
        label_font = QFont("Outfit", 9)
        self.lbl_status = QLabel("STATUS: Active Monitoring", self.frame)
        self.lbl_status.setFont(label_font)
        self.lbl_status.setStyleSheet("color: #34D399; font-weight: bold;")
        
        self.lbl_app = QLabel("Current App: Idle", self.frame)
        self.lbl_app.setFont(label_font)
        self.lbl_app.setStyleSheet("color: #E2E8F0;")
        
        self.lbl_faces = QLabel("Faces Detected: 0", self.frame)
        self.lbl_faces.setFont(label_font)
        self.lbl_faces.setStyleSheet("color: #94A3B8;")
        
        self.lbl_verdict = QLabel("Verdict: Safe", self.frame)
        self.lbl_verdict.setFont(QFont("Outfit", 9, QFont.Bold))
        self.lbl_verdict.setStyleSheet("color: #10B981;")
        
        # Assemble
        frame_layout.addWidget(self.lbl_title)
        frame_layout.addWidget(self.lbl_status)
        frame_layout.addWidget(self.lbl_app)
        frame_layout.addWidget(self.lbl_faces)
        frame_layout.addWidget(self.lbl_verdict)
        
        main_layout.addWidget(self.frame)
        
        self.setFixedSize(220, 140)

    def update_style(self, is_alert=False):
        """
        Updates the frame color scheme to red gradient during alarm states.
        """
        if is_alert:
            self.frame.setStyleSheet("""
                QFrame#MainFrame {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(239, 68, 68, 0.9), stop:1 rgba(17, 24, 39, 0.95));
                    border: 2px solid rgba(239, 68, 68, 0.7);
                    border-radius: 12px;
                }
            """)
        else:
            self.frame.setStyleSheet("""
                QFrame#MainFrame {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(17, 24, 39, 0.9), stop:1 rgba(15, 23, 42, 0.95));
                    border: 1px solid rgba(255, 255, 255, 0.08);
                    border-radius: 12px;
                }
            """)

    def update_status(self, app_name, face_count, label=None, confidence=0.0):
        """
        Dynamically refreshes the widget's parameters based on real-time screen logs.
        """
        self.lbl_app.setText(f"App: {app_name[:18]}")
        self.lbl_faces.setText(f"Faces Detected: {face_count}")
        
        if face_count == 0:
            self.lbl_status.setText("STATUS: Active Monitoring")
            self.lbl_status.setStyleSheet("color: #34D399;")
            self.lbl_verdict.setText("Verdict: No faces")
            self.lbl_verdict.setStyleSheet("color: #94A3B8;")
            self.update_style(is_alert=False)
        else:
            if label == "Fake":
                self.lbl_status.setText("STATUS: ALERT")
                self.lbl_status.setStyleSheet("color: #F87171; font-weight: bold;")
                self.lbl_verdict.setText(f"VERDICT: FAKE ({confidence:.1f}%)")
                self.lbl_verdict.setStyleSheet("color: #EF4444; font-weight: bold;")
                self.update_style(is_alert=True)
            else:
                self.lbl_status.setText("STATUS: Protected")
                self.lbl_status.setStyleSheet("color: #34D399;")
                self.lbl_verdict.setText(f"VERDICT: REAL ({confidence:.1f}%)")
                self.lbl_verdict.setStyleSheet("color: #10B981;")
                self.update_style(is_alert=False)
                
    # Enable window dragging via clicking and moving
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()
