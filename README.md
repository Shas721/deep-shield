# DeepShield AI: Real-Time Deepfake Detection and Prevention System

DeepShield AI is a local cyber security desktop monitoring application that operates continuously in the background to protect users from manipulated (deepfake) or synthetic facial media. It automatically monitors the active window (e.g. Chrome, Zoom, Discord, Teams), performs real-time face detection, and runs local AI classification. 

Whenever a deepfake face is detected, it flags a desktop notification, saves metadata and screenshot crops locally, and renders a Grad-CAM explainability heatmap highlighting the manipulated facial zones.

---

## Key Features

- **Continuous Background Monitoring**: Sits in the system tray and monitors active applications at configurable intervals.
- **Active Window Capture Optimization**: Coordinates macOS active window frames via AppleScript and captures them with the `mss` library, minimizing performance footprint.
- **On-Device Inference**: Powered by local TensorFlow CNN classification and MediaPipe Face Detection. No cloud calls, no data uploads.
- **Threat Explainability (Grad-CAM)**: Calculates gradient activations of final convolution layers to generate visual heatmaps overlaying suspicious facial details.
- **HUD Floating Widget**: A draggable, translucent overlay HUD showing current active application, face count, and classification verdict. Alerts turn the HUD red.
- **SQLite Audit Logs**: Stores timestamps, window titles, predictions, threat confidences, crop directories, and latency metrics locally in `deepshield.db`.
- **Analytics Control Center**: PySide6 administration dashboard featuring analytical charts (ratio distribution, application count histograms), historical records table with filtering, and CSV/PDF export actions.

---

## Directory Structure

```
DeepShield-AI/
│
├── README.md               # App documentation and deployment guide
├── requirements.txt        # Python package dependencies
├── config.json             # Modifiable settings profile (created on boot)
├── deepshield.db           # SQLite database storing threat history logs (created on boot)
│
├── desktop/
│     └── main.py           # Application Entrypoint, thread managers, and Tray icon menu
│
├── ui/
│     ├── main_window.py     # Main Administration Dashboard containing analytics
│     ├── floating_widget.py # Draggable HUD always-on-top transparent panel
│     └── gradcam_viewer.py  # Modal dialog demonstrating Grad-CAM heatmaps
│
├── backend/
│     ├── settings/
│     │     └── config.py           # JSON profile load/save scripts
│     ├── capture/
│     │     └── window_capture.py   # Coordinate finder and screen grabber
│     ├── monitor/
│     │     └── app_tracker.py      # Frontmost window and app parser
│     ├── face_detection/
│     │     └── face_detector.py    # MediaPipe Face Detection pipeline
│     ├── deepfake_model/
│     │     ├── inference.py        # CNN Classifier pipeline
│     │     └── gradcam.py          # Explainability gradient heatmap generator
│     ├── history/
│     │     └── database/
│     │           └── db_manager.py # SQLite CRUD operations
│     ├── notifications/
│     │     └── notifier.py         # Native macOS user notification script
│     └── utils/
│           └── pdf_report.py       # Activity Audit Report generator in PDF format
│
├── models/
│     └── model.h5          # Loaded CNN classification weights file
│
├── assets/
│     ├── logo.png          # App branding icon
│     └── banner.png        # Marketing graphic
│
├── screenshots/
│     └── detections/       # Saved screenshots and crops of flagged deepfakes
└── logs/
```

---

## Installation & Setup

1. **Navigate to the Project Root**:
   ```bash
   cd /Users/shashankj/Desktop/deepfake
   ```

2. **Activate Virtual Environment (Recommended)**:
   ```bash
   source venv/bin/activate
   ```

3. **Install Dependencies**:
   Install PySide6 and support libraries:
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify Relocated Weights**:
   Ensure your model file exists in `models/model.h5`. (The script automatically moves this during the workspace initialization).

---

## Running the System

Start the desktop monitoring agent using Python:
```bash
python3 desktop/main.py
```

### Application Interactions

- **System Tray Icon**: Minimizing the main dashboard or closing it hides it to the system tray. Double-click the tray icon or choose **Open Dashboard Menu** to bring it back. To close the entire app, click **Shut Down DeepShield** in the tray menu.
- **Real-Time Verification**:
  - The HUD floating widget will display at the top right of your primary monitor. Drag it anywhere you like.
  - Open a web browser or image viewer containing human faces. 
  - When the agent detects a face, the floating widget will count them and calculate the threat verdict.
  - If a manipulated face matches prediction criteria, a macOS banner alert will appear, and a **Grad-CAM Forensic Alert** window will display the heatmaps detailing the anomalies.
- **Dashboard Auditing**:
  - In **Live Analytics**, review statistical percentages and application rankings.
  - In **System Log History**, query specific applications, clean/clear database entries, or export reports to CSV or PDF files.
