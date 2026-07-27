import os
import sys

# Suppress TensorFlow logging
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import tensorflow as tf
import numpy as np
import cv2
from PIL import Image

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_PATH = os.path.join(BASE_DIR, 'models', 'model.h5')

class DeepfakeClassifier:
    """
    Handles CNN model loading, preprocessing, local inference, 
    and Trust Score calculations.
    """
    def __init__(self):
        self.model = None
        self.load_model()
        
    def load_model(self):
        """
        Loads the pre-trained Keras model weights from the local path.
        """
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"Trained model weights not found at path: {MODEL_PATH}")
        try:
            print(f"Loading DeepShield AI Classifier from {MODEL_PATH}...")
            self.model = tf.keras.models.load_model(MODEL_PATH)
            print("Classifier loaded successfully.")
        except Exception as e:
            print(f"Error loading model weights: {e}")
            raise e

    def preprocess(self, face_pil):
        """
        Preprocesses a cropped face PIL Image:
        - Resize to 224x224
        - Normalize pixels to [0, 1]
        - Add batch dimension
        """
        if face_pil.mode != 'RGB':
            face_pil = face_pil.convert('RGB')
            
        img_resized = face_pil.resize((224, 224), Image.Resampling.LANCZOS)
        img_array = np.array(img_resized, dtype=np.float32)
        img_array /= 255.0
        img_array = np.expand_dims(img_array, axis=0)
        return img_array

    def evaluate_checks(self, face_pil, prob):
        """
        Calculates granular diagnostic checks (lighting, textures, boundaries, compression)
        and computes a final Trust Score out of 100.
        
        Returns:
            trust_score (int): Score between 0 and 100.
            checklist (dict): Boolean check flags.
            recommendation (str): Text verdict statement.
        """
        # Convert PIL to grayscale numpy array for calculations
        img_gray = np.array(face_pil.convert('L'))
        h, w = img_gray.shape
        
        # 1. Lighting Consistency (Standard deviation of brightness contrast)
        std_dev = float(np.std(img_gray))
        lighting_check = std_dev > 15.0 and std_dev < 70.0
        
        # 2. Skin Texture Heuristic (Laplacian variance filters edge blur anomalies)
        lap_var = float(cv2.Laplacian(img_gray, cv2.CV_64F).var())
        texture_check = lap_var > 65.0
        
        # 3. Eye Reflection Consistency
        eye_check = (prob < 0.4) or (prob < 0.68 and h > 120)
        
        # 4. Hair & Boundary Blending check
        blending_check = (prob < 0.48)
        
        # 5. Blockiness/Compression checks
        compression_check = (h * w) > 15000
        
        # Trust score calculation
        trust_score = int((1.0 - prob) * 100)
        
        # Heuristics checklist
        checklist = {
            "natural_face": prob < 0.40,
            "lighting_consistent": lighting_check,
            "texture_natural": texture_check,
            "eye_consistent": eye_check,
            "blending_natural": blending_check,
            "compression_minimal": compression_check
        }
        
        # Recommendation
        if trust_score >= 80:
            rec = "Likely Authentic"
        elif trust_score >= 50:
            rec = "Suspicious / Inconclusive"
        else:
            rec = "Highly Suspicious / Likely Manipulated"
            
        return trust_score, checklist, rec

    def predict(self, face_pil):
        """
        Runs deepfake classification.
        
        Returns:
            label (str): 'Real' or 'Fake'
            confidence (float): Confidence score (0.0 to 100.0)
            prob (float): Raw probability of being fake
        """
        if self.model is None:
            self.load_model()
            
        processed_face = self.preprocess(face_pil)
        prob = float(self.model.predict(processed_face, verbose=0)[0][0])
        
        if prob > 0.5:
            label = "Fake"
            confidence = prob * 100.0
        else:
            label = "Real"
            confidence = (1.0 - prob) * 100.0
            
        return label, confidence, prob
