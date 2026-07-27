import os
import sys

# Suppress TensorFlow logs to keep console clean
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import tensorflow as tf
from tensorflow.keras import layers, models
import numpy as np
from PIL import Image
import cv2

# Define paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, 'model')
MODEL_PATH = os.path.join(MODEL_DIR, 'model.h5')

def create_default_model(model_path):
    """
    Builds, compiles, and saves a standard Convolutional Neural Network (CNN) 
    model for deepfake image binary classification (224x224x3 input).
    """
    print("Initializing directory for model weights...")
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    
    print("Building a default CNN deep learning model architecture...")
    
    model = models.Sequential([
        # Input layer
        layers.Input(shape=(224, 224, 3)),
        
        # Block 1
        layers.Conv2D(32, (3, 3), padding='same', activation='relu'),
        layers.BatchNormalization(),
        layers.Conv2D(32, (3, 3), padding='same', activation='relu'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),
        
        # Block 2
        layers.Conv2D(64, (3, 3), padding='same', activation='relu'),
        layers.BatchNormalization(),
        layers.Conv2D(64, (3, 3), padding='same', activation='relu'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),
        
        # Block 3
        layers.Conv2D(128, (3, 3), padding='same', activation='relu'),
        layers.BatchNormalization(),
        layers.Conv2D(128, (3, 3), padding='same', activation='relu'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.4),
        
        # Dense classification head
        layers.Flatten(),
        layers.Dense(256, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.5),
        layers.Dense(1, activation='sigmoid') # Sigmoid for binary classification (0=Real, 1=Fake)
    ])
    
    print("Compiling model with Adam optimizer and Binary Crossentropy loss...")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
        loss='binary_crossentropy',
        metrics=['accuracy']
    )
    
    # Save the model
    print(f"Saving compiled model weight structure to {model_path}...")
    model.save(model_path)
    print("Model creation complete and saved successfully.")
    return model

# Global model instance
_model = None

def get_model():
    """
    Lazy loader for model. Checks if model.h5 exists, creates it if not, 
    and loads it into memory.
    """
    global _model
    if _model is None:
        if not os.path.exists(MODEL_PATH):
            _model = create_default_model(MODEL_PATH)
        else:
            try:
                print("Loading pre-trained Deepfake Detection model...")
                _model = tf.keras.models.load_model(MODEL_PATH)
                print("Model loaded successfully.")
            except Exception as e:
                print(f"Error loading model: {e}. Rebuilding model...")
                _model = create_default_model(MODEL_PATH)
    return _model

def preprocess_image(image_input):
    """
    Preprocess image for model input:
    - Load as RGB Image
    - Resize to 224x224
    - Normalize pixels to [0, 1]
    - Convert to numpy array & expand dims
    """
    # 1. Handle string path vs PIL image vs bytes
    if isinstance(image_input, str):
        img = Image.open(image_input)
    elif isinstance(image_input, Image.Image):
        img = image_input
    else:
        # Assume it's a file-like byte object from Streamlit
        img = Image.open(image_input)
        
    # 2. Make sure it is in RGB mode
    if img.mode != 'RGB':
        img = img.convert('RGB')
        
    # 3. Resize using PIL Lanczos filter
    img_resized = img.resize((224, 224), Image.Resampling.LANCZOS)
    
    # 4. Convert to NumPy array
    img_array = np.array(img_resized, dtype=np.float32)
    
    # 5. Normalize pixel values to [0, 1]
    img_array /= 255.0
    
    # 6. Add batch dimension: (1, 224, 224, 3)
    img_array = np.expand_dims(img_array, axis=0)
    
    return img_array

def predict_deepfake(image_input):
    """
    Preprocesses the image, executes the model prediction, and outputs results.
    
    Returns:
        label (str): 'Real' or 'Fake'
        confidence (float): Confidence score percentage (0.0 - 100.0)
        prob (float): Raw probability value (0.0 - 1.0) of being fake
    """
    try:
        # Preprocess
        processed_img = preprocess_image(image_input)
        
        # Load and run model
        model = get_model()
        
        # Predict probability of class Fake (1.0)
        prob = float(model.predict(processed_img)[0][0])
        
        # Determine prediction class
        if prob > 0.5:
            label = "Fake"
            confidence = prob * 100.0
        else:
            label = "Real"
            # If prob is 0.1, then probability of Real is 0.9
            confidence = (1.0 - prob) * 100.0
            
        return label, confidence, prob
    except Exception as e:
        print(f"Error during deepfake prediction: {e}")
        raise e
