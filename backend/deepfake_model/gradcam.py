import os
import tensorflow as tf
import numpy as np
import cv2
from PIL import Image

def get_last_conv_layer_name(model):
    """
    Finds the name of the final Conv2D layer in the Keras model dynamically.
    """
    for layer in reversed(model.layers):
        if isinstance(layer, tf.keras.layers.Conv2D):
            return layer.name
    return None

def generate_gradcam(face_pil, model):
    """
    Generates a Grad-CAM heatmap overlaid on a face PIL image.
    
    Returns:
        overlaid_img (PIL.Image): Cropped face image with colored heatmap overlays.
        heatmap_raw (numpy.ndarray): Raw normalized heatmap.
    """
    try:
        # 1. Preprocess image
        if face_pil.mode != 'RGB':
            face_pil = face_pil.convert('RGB')
        w, h = face_pil.size
        
        img_resized = face_pil.resize((224, 224), Image.Resampling.LANCZOS)
        img_array = np.array(img_resized, dtype=np.float32) / 255.0
        img_array = np.expand_dims(img_array, axis=0)
        
        # 2. Get last conv layer name
        last_conv_layer_name = get_last_conv_layer_name(model)
        if not last_conv_layer_name:
            print("Warning: No Conv2D layer found in model. Grad-CAM skipped.")
            return face_pil, None
            
        # 3. Build gradient extraction model
        grad_model = tf.keras.models.Model(
            inputs=model.inputs,
            outputs=[model.get_layer(last_conv_layer_name).output, model.output]
        )
        
        # 4. Compute gradient of output node with respect to conv outputs
        with tf.GradientTape() as tape:
            conv_outputs, predictions = grad_model(img_array)
            # Binary classification uses a single node (Sigmoid output)
            loss_value = predictions[:, 0]
            
        # Gradient of loss with respect to features
        grads = tape.gradient(loss_value, conv_outputs)
        
        # Average gradients across spatial dimensions (global average pooling)
        pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
        
        # Multiply conv outputs by pooled gradients
        conv_outputs = conv_outputs[0]
        heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
        heatmap = tf.squeeze(heatmap)
        
        # Apply ReLU to retain only positive gradients that contribute to classification
        heatmap = tf.maximum(heatmap, 0)
        max_val = tf.math.reduce_max(heatmap)
        if max_val > 0:
            heatmap = heatmap / max_val
            
        heatmap_np = heatmap.numpy()
        
        # 5. Overlay on face image
        original_img_np = np.array(face_pil)
        
        # Resize heatmap to match face size
        heatmap_resized = cv2.resize(heatmap_np, (w, h))
        heatmap_255 = np.uint8(255 * heatmap_resized)
        
        # Apply JET color map (blue to red gradients)
        colormap = cv2.applyColorMap(heatmap_255, cv2.COLORMAP_JET)
        colormap_rgb = cv2.cvtColor(colormap, cv2.COLOR_BGR2RGB)
        
        # Superimpose colormap on face (40% alpha blend)
        overlaid_np = cv2.addWeighted(colormap_rgb, 0.45, original_img_np, 0.55, 0)
        overlaid_img = Image.fromarray(overlaid_np)
        
        return overlaid_img, heatmap_np
        
    except Exception as e:
        print(f"Error generating Grad-CAM heatmap visualization: {e}")
        # Return original face on error so we don't break GUI
        return face_pil, None
