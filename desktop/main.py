import os
import sys
import time
import uuid
import json
from datetime import datetime

# Set up Workspace directory to python search path
WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if WORKSPACE_DIR not in sys.path:
    sys.path.insert(0, WORKSPACE_DIR)

# PySide6 components
from PySide6.QtWidgets import QApplication, QSystemTrayIcon, QMenu, QMessageBox
from PySide6.QtCore import QThread, Signal, Slot, QTimer
from PySide6.QtGui import QIcon, QAction

# Backend components
from backend.settings.config import load_config
from backend.history.database.db_manager import init_db, log_prediction, generate_next_case_id
from backend.capture.window_capture import capture_active_window
from backend.monitor.app_tracker import get_active_app_info
from backend.face_detection.face_detector import FaceDetector
from backend.deepfake_model.inference import DeepfakeClassifier
from backend.deepfake_model.gradcam import generate_gradcam
from backend.notifications.notifier import show_desktop_notification

# UI components
from ui.main_window import MainWindow
from ui.floating_widget import FloatingWidget
from ui.gradcam_viewer import GradCamViewer

WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCREENSHOTS_DIR = os.path.join(WORKSPACE_DIR, 'screenshots')
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

class MonitorWorker(QThread):
    """
    Background worker thread running the screenshooting, face detection, 
    and deep learning classification loops.
    """
    stats_updated = Signal(str, int, str, float)  # app_name, face_count, verdict, confidence_or_trust
    alert_triggered = Signal(object, object, str, float)  # PIL original face, PIL Grad-CAM face, app_name, confidence

    def __init__(self):
        super().__init__()
        self.running = True
        self.paused = False
        
    def run(self):
        print("Starting local backend monitoring worker thread...")
        
        # Load local models inside QThread to bind TensorFlow context to this thread
        try:
            detector = FaceDetector()
            classifier = DeepfakeClassifier()
        except Exception as e:
            print(f"FATAL: Failed to initialize AI pipelines in worker thread: {e}")
            return
            
        while self.running:
            # Check configurations at loop interval
            config = load_config()
            interval = config.get('capture_interval', 1.0)
            threshold = config.get('confidence_threshold', 50.0)
            enable_notifications = config.get('enable_notifications', True)
            
            if self.paused:
                self.msleep(500)
                continue
                
            # 1. Grab screen capture and coordinates
            start_time = time.time()
            img, bounds = capture_active_window()
            
            # 2. Get window app metadata
            app_name, window_title = get_active_app_info()
            
            # 3. Detect faces
            faces = detector.detect_faces(img)
            face_count = len(faces)
            
            # Update live stats widgets
            if face_count == 0:
                self.stats_updated.emit(app_name, 0, "Real", 100.0)
            else:
                highest_fake_confidence = 0.0
                worst_face = None
                worst_face_overlaid = None
                worst_face_trust = 100
                
                # Predict on all visible faces
                for idx, face_data in enumerate(faces):
                    face_crop = face_data['crop']
                    
                    try:
                        label, confidence, prob = classifier.predict(face_crop)
                        trust_score, checks, rec = classifier.evaluate_checks(face_crop, prob)
                    except Exception as e:
                        print(f"Inference error: {e}")
                        continue
                        
                    # Calculate execution time
                    latency = time.time() - start_time
                    
                    screenshot_relative_path = None
                    case_id = generate_next_case_id()
                    
                    # Generate Grad-CAM for explainability
                    overlaid_face, _ = generate_gradcam(face_crop, classifier.model)
                    
                    # 4. If target is classified as Fake, perform alarms & logging
                    if label == "Fake" and confidence >= threshold:
                        if confidence > highest_fake_confidence:
                            highest_fake_confidence = confidence
                            worst_face = face_data
                            worst_face_overlaid = overlaid_face
                            worst_face_trust = trust_score
                            
                        # Save screenshot folder
                        timestamp_id = datetime.now().strftime('%Y%m%d_%H%M%S') + f"_{uuid.uuid4().hex[:6]}"
                        detection_folder = os.path.join(SCREENSHOTS_DIR, 'detections', timestamp_id)
                        os.makedirs(detection_folder, exist_ok=True)
                        
                        screen_path = os.path.join(detection_folder, 'screen.png')
                        face_path = os.path.join(detection_folder, 'face.png')
                        heatmap_path = os.path.join(detection_folder, 'heatmap.png')
                        meta_path = os.path.join(detection_folder, 'metadata.json')
                        
                        img.save(screen_path)
                        face_crop.save(face_path)
                        overlaid_face.save(heatmap_path)
                        
                        screenshot_relative_path = os.path.join('screenshots', 'detections', timestamp_id)
                        
                        # Metadata details
                        metadata = {
                            'case_id': case_id,
                            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                            'application': app_name,
                            'window_title': window_title,
                            'confidence': confidence,
                            'probability': prob,
                            'trust_score': trust_score,
                            'latency_seconds': latency
                        }
                        
                        with open(meta_path, 'w') as f:
                            json.dump(metadata, f, indent=4)
                            
                        # Trigger system notification
                        if enable_notifications:
                            notification_msg = f"Case: {case_id}\nApp: {app_name}\nTrust Score: {trust_score}/100"
                            show_desktop_notification("⚠️ Deepfake Threat Flagged", notification_msg)
                            
                    # Log prediction to SQLite DB
                    checks_json = json.dumps(checks)
                    log_prediction(
                        case_id,
                        app_name, 
                        window_title, 
                        label, 
                        confidence,
                        trust_score,
                        checks_json,
                        screenshot_relative_path, 
                        latency
                    )
                    
                # Signal updates to GUI
                if highest_fake_confidence > 0.0 and worst_face:
                    # Emit alert
                    self.alert_triggered.emit(
                        worst_face['crop'], 
                        worst_face_overlaid, 
                        app_name, 
                        highest_fake_confidence
                    )
                    self.stats_updated.emit(app_name, face_count, "Fake", worst_face_trust)
                else:
                    # All faces are Real
                    self.stats_updated.emit(app_name, face_count, "Real", trust_score)
            
            # Sleep until next check interval
            self.msleep(int(interval * 1000))
            
        detector.close()

class DeepShieldApp:
    """
    Main application manager handling Tray Icon menu and coordinating windows.
    """
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)
        
        # Init DB
        init_db()
        
        # Windows
        self.main_window = MainWindow(start_callback=self.resume_monitor, stop_callback=self.pause_monitor)
        self.floating_widget = FloatingWidget()
        
        # Background monitor thread
        self.worker = MonitorWorker()
        self.worker.stats_updated.connect(self.update_widgets)
        self.worker.alert_triggered.connect(self.show_alert)
        self.worker.start()
        
        # Set up tray
        self.tray = QSystemTrayIcon(self.app)
        self.setup_tray()
        
        # Position floating widget at top right
        screen_geometry = self.app.primaryScreen().geometry()
        self.floating_widget.move(screen_geometry.width() - 240, 60)
        self.floating_widget.show()
        
        # Default start state
        self.main_window.show()
        
    def setup_tray(self):
        # Set logo icon
        logo_path = os.path.join(WORKSPACE_DIR, 'assets', 'logo.png')
        if os.path.exists(logo_path):
            self.tray.setIcon(QIcon(logo_path))
        else:
            self.tray.setIcon(QIcon())
            
        menu = QMenu()
        
        act_show = QAction("Open Dashboard Menu", menu)
        act_show.triggered.connect(self.show_dashboard)
        
        self.act_toggle = QAction("Pause Monitoring", menu)
        self.act_toggle.triggered.connect(self.toggle_monitoring)
        
        act_quit = QAction("Shut Down DeepShield", menu)
        act_quit.triggered.connect(self.shutdown)
        
        menu.addAction(act_show)
        menu.addAction(self.act_toggle)
        menu.addSeparator()
        menu.addAction(act_quit)
        
        self.tray.setContextMenu(menu)
        self.tray.show()
        self.tray.activated.connect(self.tray_activated)

    def tray_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.show_dashboard()

    def show_dashboard(self):
        self.main_window.show()
        self.main_window.raise_()
        self.main_window.activateWindow()

    def toggle_monitoring(self):
        if self.worker.paused:
            self.resume_monitor()
            self.act_toggle.setText("Pause Monitoring")
            self.main_window.monitoring_active = True
            self.main_window.btn_toggle.setText("Pause Monitoring")
            self.main_window.btn_toggle.setStyleSheet("background-color: #2563EB;")
        else:
            self.pause_monitor()
            self.act_toggle.setText("Resume Monitoring")
            self.main_window.monitoring_active = False
            self.main_window.btn_toggle.setText("Resume Monitoring")
            self.main_window.btn_toggle.setStyleSheet("background-color: #059669;")

    def pause_monitor(self):
        self.worker.paused = True
        self.floating_widget.lbl_status.setText("STATUS: Paused")
        self.floating_widget.lbl_status.setStyleSheet("color: #F59E0B;")

    def resume_monitor(self):
        self.worker.paused = False
        self.floating_widget.lbl_status.setText("STATUS: Active Monitoring")
        self.floating_widget.lbl_status.setStyleSheet("color: #34D399;")

    @Slot(str, int, str, float)
    def update_widgets(self, app_name, face_count, verdict, confidence):
        self.floating_widget.update_status(app_name, face_count, verdict, confidence)

    @Slot(object, object, str, float)
    def show_alert(self, original_face, gradcam_face, app_name, confidence):
        """
        Creates and executes the Grad-CAM explainability modal dialog.
        """
        dialog = GradCamViewer(original_face, gradcam_face, app_name, confidence, self.main_window)
        dialog.exec()

    def shutdown(self):
        print("Stopping background monitor thread...")
        self.worker.running = False
        self.worker.wait()
        
        print("Closing floating status widget...")
        self.floating_widget.close()
        
        print("Closing main dashboard window...")
        self.main_window.close()
        
        print("Exiting application...")
        self.app.quit()

    def run(self):
        return self.app.exec()

def main():
    app = DeepShieldApp()
    sys.exit(app.run())

if __name__ == "__main__":
    main()
