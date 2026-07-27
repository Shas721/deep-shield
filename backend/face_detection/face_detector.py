import os
import cv2
import numpy as np
from PIL import Image

class FaceDetector:
    """
    Unified face detection manager. Dynamically binds to MediaPipe,
    falling back to OpenCV's localized Haar Cascade detector if MediaPipe 
    initialization errors occur (common under Python 3.13+).
    """
    def __init__(self, min_detection_confidence=0.5):
        self.use_mediapipe = True
        try:
            import mediapipe as mp
            self.mp_face_detection = mp.solutions.face_detection
            self.face_detector = self.mp_face_detection.FaceDetection(
                model_selection=1,  # 1 for full range (within 5 meters)
                min_detection_confidence=min_detection_confidence
            )
            print("MediaPipe Face Detection engine initialized successfully.")
        except Exception as e:
            print(f"Warning: MediaPipe engine load failed ({e}). Falling back to OpenCV Haar Cascade classifier.")
            self.use_mediapipe = False
            
            # Load local cascade
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            
            if self.face_cascade.empty():
                # Fallback: check inside models/ directory
                base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                local_xml_path = os.path.join(base_dir, 'models', 'haarcascade_frontalface_default.xml')
                
                if not os.path.exists(local_xml_path):
                    import urllib.request
                    import ssl
                    url = "https://raw.githubusercontent.com/opencv/opencv/master/data/haarcascades/haarcascade_frontalface_default.xml"
                    try:
                        print("OpenCV cascade XML missing. Downloading from GitHub...")
                        os.makedirs(os.path.dirname(local_xml_path), exist_ok=True)
                        # Create an unverified SSL context to bypass macOS missing cert store errors
                        ctx = ssl._create_unverified_context()
                        with urllib.request.urlopen(url, context=ctx) as response:
                            with open(local_xml_path, 'wb') as out_file:
                                out_file.write(response.read())
                        print("Haar Cascade XML cached locally.")
                    except Exception as ex:
                        print(f"Failed to download Haar cascade XML: {ex}")
                
                self.face_cascade = cv2.CascadeClassifier(local_xml_path)
                
            if self.face_cascade.empty():
                print("Error: OpenCV Haar Cascade XML could not be loaded anywhere.")
            else:
                print("OpenCV Haar Cascade face detector initialized successfully.")

    def detect_faces(self, pil_image):
        """
        Detects faces in a PIL Image.
        
        Returns:
            list of dict: Each dict containing:
                - 'crop' (PIL.Image): Cropped face region with padding.
                - 'bbox' (tuple): Coordinates (xmin, ymin, width, height) of bounding box.
                - 'bbox_padded' (tuple): Coordinates with padding.
        """
        if self.use_mediapipe:
            return self._detect_mediapipe(pil_image)
        else:
            return self._detect_opencv(pil_image)

    def _detect_mediapipe(self, pil_image):
        try:
            # Convert PIL image to RGB numpy array
            img_np = np.array(pil_image)
            h, w, c = img_np.shape
            
            # Process frame
            results = self.face_detector.process(img_np)
            
            faces = []
            if results.detections:
                for detection in results.detections:
                    bbox_data = detection.location_data.relative_bounding_box
                    
                    # Convert normalized relative coordinates to absolute pixels
                    xmin = int(bbox_data.xmin * w)
                    ymin = int(bbox_data.ymin * h)
                    width = int(bbox_data.width * w)
                    height = int(bbox_data.height * h)
                    
                    # Apply 15% extra padding to crop face naturally
                    pad_w = int(width * 0.15)
                    pad_h = int(height * 0.15)
                    
                    xmin_pad = max(0, xmin - pad_w)
                    ymin_pad = max(0, ymin - pad_h)
                    xmax_pad = min(w, xmin + width + pad_w)
                    ymax_pad = min(h, ymin + height + pad_h)
                    
                    crop_w = xmax_pad - xmin_pad
                    crop_h = ymax_pad - ymin_pad
                    
                    if crop_w > 10 and crop_h > 10:
                        cropped_face = pil_image.crop((xmin_pad, ymin_pad, xmax_pad, ymax_pad))
                        faces.append({
                            'crop': cropped_face,
                            'bbox': (xmin, ymin, width, height),
                            'bbox_padded': (xmin_pad, ymin_pad, crop_w, crop_h)
                        })
            return faces
        except Exception as e:
            print(f"Error during MediaPipe face detection: {e}")
            return []

    def _detect_opencv(self, pil_image):
        try:
            if self.face_cascade.empty():
                return []
                
            # Convert PIL image to RGB numpy array
            img_np = np.array(pil_image)
            h, w, c = img_np.shape
            
            # Convert RGB (PIL) to Grayscale (OpenCV Cascade requires grayscale)
            gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
            
            # Detect multi-scale
            rects = self.face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5, 
                minSize=(40, 40)
            )
            
            faces = []
            for (x, y, w_face, h_face) in rects:
                # Apply 15% extra padding to match crops
                pad_w = int(w_face * 0.15)
                pad_h = int(h_face * 0.15)
                
                xmin_pad = max(0, x - pad_w)
                ymin_pad = max(0, y - pad_h)
                xmax_pad = min(w, x + w_face + pad_w)
                ymax_pad = min(h, y + h_face + pad_h)
                
                crop_w = xmax_pad - xmin_pad
                crop_h = ymax_pad - ymin_pad
                
                if crop_w > 10 and crop_h > 10:
                    cropped_face = pil_image.crop((xmin_pad, ymin_pad, xmax_pad, ymax_pad))
                    faces.append({
                        'crop': cropped_face,
                        'bbox': (x, y, w_face, h_face),
                        'bbox_padded': (xmin_pad, ymin_pad, crop_w, crop_h)
                    })
            return faces
        except Exception as e:
            print(f"Error during OpenCV Haar Cascade face detection: {e}")
            return []

    def close(self):
        """
        Releases detection engine structures.
        """
        if self.use_mediapipe:
            try:
                self.face_detector.close()
            except Exception:
                pass
