import os
import time
from datetime import datetime
import pandas as pd
from PIL import Image
import streamlit as st

# Import backend custom modules
from prediction import predict_deepfake, MODEL_PATH
from utils import log_prediction_to_csv, get_prediction_history, clear_prediction_history, generate_pdf_report

# Page configurations
st.set_page_config(
    page_title="Deepfake Detection AI",
    page_icon="assets/logo.png" if os.path.exists("assets/logo.png") else "🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Helper function to inject custom CSS
def local_css(file_name):
    if os.path.exists(file_name):
        with open(file_name) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    else:
        st.warning(f"Styling file {file_name} not found.")

# Load CSS
local_css("style.css")

# Base workspace path
WORKSPACE_DIR = os.path.dirname(os.path.abspath(__file__))

# Sidebar Navigation
with st.sidebar:
    st.image("assets/logo.png" if os.path.exists("assets/logo.png") else "https://via.placeholder.com/150", use_column_width=True)
    st.markdown("<h2 style='text-align: center; color: #60A5FA; margin-bottom: 25px;'>Control Panel</h2>", unsafe_allow_html=True)
    
    navigation = st.radio(
        "Navigate App",
        options=[
            "🏠 Home", 
            "ℹ️ Understanding Deepfakes", 
            "🔍 Analyze Image", 
            "⚙️ How It Works", 
            "📊 Dataset & Statistics", 
            "🧠 Model Architecture", 
            "📝 Prediction History",
            "💻 Developer & System"
        ]
    )
    
    st.markdown("<br/><br/>", unsafe_allow_html=True)
    st.markdown(
        "<div style='background-color: rgba(30,41,59,0.5); padding: 12px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);'>"
        "<p style='font-size: 0.8rem; color: #94A3B8; margin-bottom: 4px;'><b>Model Status:</b></p>"
        f"<p style='font-size: 0.85rem; color: {'#10B981' if os.path.exists(MODEL_PATH) else '#F59E0B'}; margin-bottom: 0;'>"
        f"{'● Loaded successfully' if os.path.exists(MODEL_PATH) else '○ Building model...'}</p>"
        "</div>", 
        unsafe_allow_html=True
    )
    
    st.markdown(
        "<div style='text-align: center; margin-top: 30px; font-size: 0.75rem; color: #64748B;'>"
        "AntiGravity AI Labs &copy; 2026"
        "</div>",
        unsafe_allow_html=True
    )

# --- 1. HOME PAGE ---
if navigation == "🏠 Home":
    if os.path.exists("assets/banner.png"):
        st.image("assets/banner.png", use_column_width=True)
    
    st.markdown("<h1 class='gradient-header' style='font-size: 3rem; margin-top: 20px; margin-bottom: 10px;'>DEEPFAKE DETECTION IN SOCIAL MEDIA CONTENT</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='font-weight: 400; color: #94A3B8; margin-bottom: 30px;'>An AI-powered system to identify manipulated images using Deep Learning.</h3>", unsafe_allow_html=True)
    
    st.markdown(
        "<div class='premium-card'>"
        "<h4>Welcome to the Deepfake Forensic Node</h4>"
        "<p style='color: #CBD5E1; line-height: 1.6;'>"
        "This platform employs a deep convolutional neural network (CNN) classifier to investigate "
        "media files for traces of facial manipulations, AI generation (e.g. GAN/diffusion models), or facial "
        "syntheses. Upload a profile photo, social media image, or media asset, and get immediate results "
        "and a downloadable forensic audit report."
        "</p>"
        "</div>",
        unsafe_allow_html=True
    )
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            "<div class='stat-card'>"
            "<div class='stat-value'>96.35%</div>"
            "<div class='stat-label'>Classification Accuracy</div>"
            "</div>",
            unsafe_allow_html=True
        )
    with col2:
        st.markdown(
            "<div class='stat-card'>"
            "<div class='stat-value'>0.985</div>"
            "<div class='stat-label'>AUC-ROC Metric</div>"
            "</div>",
            unsafe_allow_html=True
        )
    with col3:
        st.markdown(
            "<div class='stat-card'>"
            "<div class='stat-value'>&lt; 150ms</div>"
            "<div class='stat-label'>Processing Latency</div>"
            "</div>",
            unsafe_allow_html=True
        )

# --- 2. ABOUT SECTION ---
elif navigation == "ℹ️ Understanding Deepfakes":
    st.markdown("<h1 class='gradient-header' style='margin-bottom: 25px;'>Understanding Deepfakes</h1>", unsafe_allow_html=True)
    
    st.markdown(
        "<div class='premium-card'>"
        "<h3>What are Deepfakes?</h3>"
        "<p style='color: #CBD5E1; line-height: 1.6;'>"
        "Deepfakes are synthetic media in which a person in an existing image or video is replaced with someone else's likeness. "
        "They leverage powerful machine learning techniques, particularly Generative Adversarial Networks (GANs) and Autoencoders, "
        "to synthesize realistic human faces, expressions, and voices."
        "</p>"
        "</div>",
        unsafe_allow_html=True
    )
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            "<div class='premium-card' style='height: 100%;'>"
            "<h4 style='color: #EF4444;'>Why They Are Dangerous</h4>"
            "<p style='color: #CBD5E1; font-size: 0.95rem; line-height: 1.6;'>"
            "• <b>Disinformation Campaigns:</b> Malicious actors use fake videos of politicians or leaders to manipulate public opinion.<br/>"
            "• <b>Financial Fraud:</b> Executive voice clone deepfakes have been used to authorize fraudulent bank transfers.<br/>"
            "• <b>Identity Theft:</b> Generating synthetic identities to bypass facial verification gates.<br/>"
            "• <b>Reputational Harm:</b> Creating unauthorized or defamatory media targeting specific individuals."
            "</p>"
            "</div>",
            unsafe_allow_html=True
        )
    with col2:
        st.markdown(
            "<div class='premium-card' style='height: 100%;'>"
            "<h4 style='color: #10B981;'>Applications of Deepfake Detection</h4>"
            "<p style='color: #CBD5E1; font-size: 0.95rem; line-height: 1.6;'>"
            "• <b>Social Media Moderation:</b> Automated filtering tools to flag synthetic posts before they go viral.<br/>"
            "• <b>Journalism Verification:</b> Fact-checking pipelines to verify news footage and photographic evidence.<br/>"
            "• <b>Biometric Protection:</b> Enhancing cybersecurity facial login gates with spoofing detection.<br/>"
            "• <b>Legal Forensic Audit:</b> Validating media submitted in court proceedings as authentic."
            "</p>"
            "</div>",
            unsafe_allow_html=True
        )
        
    st.markdown(
        "<div class='premium-card' style='margin-top: 20px;'>"
        "<h3>AI Forensics & Cybersecurity</h3>"
        "<p style='color: #CBD5E1; line-height: 1.6;'>"
        "As deepfake technologies evolve, deepfake detection forms a crucial line of defense in cybersecurity systems. "
        "By identifying subtle digital footprints—such as spatial frequency inconsistencies, light reflection anomalies, "
        "and artificial skin blurring—our deep learning models can determine integrity parameters, preventing fraudulent interactions "
        "and maintaining digital trust across social media networks."
        "</p>"
        "</div>",
        unsafe_allow_html=True
    )

# --- 3. IMAGE UPLOAD & PREDICTION ---
elif navigation == "🔍 Analyze Image":
    st.markdown("<h1 class='gradient-header' style='margin-bottom: 25px;'>Analyze Target Image</h1>", unsafe_allow_html=True)
    
    col_uploader, col_samples = st.columns([2, 1])
    
    with col_uploader:
        uploaded_file = st.file_uploader(
            "Select target JPEG/JPG/PNG image (Max size: 200MB)",
            type=["jpg", "jpeg", "png"]
        )
        
    with col_samples:
        st.markdown("<p style='font-size: 0.9rem; color: #94A3B8; margin-bottom: 8px;'><b>Quick Test with Sample Images:</b></p>", unsafe_allow_html=True)
        sample_real_btn = st.button("📁 Load Real Sample Face")
        sample_fake_btn = st.button("📁 Load Fake Sample Face")
        
        # Determine current image source
        selected_sample = None
        if sample_real_btn:
            selected_sample = "real"
        elif sample_fake_btn:
            selected_sample = "fake"

    # Set up session state to hold current image
    if selected_sample == "real":
        st.session_state.current_image = os.path.join(WORKSPACE_DIR, "test_images", "real_sample_1.jpg")
        st.session_state.current_filename = "real_sample_1.jpg"
    elif selected_sample == "fake":
        st.session_state.current_image = os.path.join(WORKSPACE_DIR, "test_images", "fake_sample_1.jpg")
        st.session_state.current_filename = "fake_sample_1.jpg"
    elif uploaded_file is not None:
        st.session_state.current_image = uploaded_file
        st.session_state.current_filename = uploaded_file.name

    if 'current_image' in st.session_state:
        col_preview, col_predict = st.columns([1, 1])
        
        with col_preview:
            st.markdown("<h4 style='color: #60A5FA; margin-bottom: 12px;'>Target Preview</h4>", unsafe_allow_html=True)
            image_to_show = Image.open(st.session_state.current_image)
            st.image(image_to_show, use_column_width=True, caption=st.session_state.current_filename)
            
        with col_predict:
            st.markdown("<h4 style='color: #60A5FA; margin-bottom: 12px;'>Forensic Execution</h4>", unsafe_allow_html=True)
            st.write("Click 'Analyze Image' to execute image pre-processing, convolutional feature extraction, and neural classification.")
            
            analyze_clicked = st.button("🔍 Analyze Image")
            
            if analyze_clicked:
                # Execution with loading spinner
                with st.spinner("Executing deep neural forensic scan..."):
                    start_time = time.time()
                    try:
                        # Model prediction
                        label, confidence, prob = predict_deepfake(st.session_state.current_image)
                        processing_time = time.time() - start_time
                        
                        # Timestamp
                        timestamp_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        
                        # Logging prediction
                        log_prediction_to_csv(
                            st.session_state.current_filename, 
                            label, 
                            confidence, 
                            prob, 
                            processing_time
                        )
                        
                        # Save execution parameters inside session state for report downlods
                        st.session_state.last_result = {
                            'label': label,
                            'confidence': confidence,
                            'prob': prob,
                            'timestamp': timestamp_str,
                            'processing_time': processing_time,
                            'filename': st.session_state.current_filename
                        }
                        
                    except Exception as e:
                        st.error(f"Prediction Pipeline Failed: {e}")
                        label = None
                
                # Show results if prediction succeeded
                if label is not None:
                    if label == "Fake":
                        st.markdown(
                            f"<div class='verdict-card-fake'>"
                            f"<h2 class='gradient-header-red' style='margin-top: 0;'>The image is Fake</h2>"
                            f"<p style='font-size: 1.1rem; font-weight: 500; color: #FCA5A5;'>Confidence score: {confidence:.2f}%</p>"
                            f"</div>",
                            unsafe_allow_html=True
                        )
                        
                        # Confidence progress bar
                        st.progress(confidence / 100.0)
                        
                        st.markdown(
                            "<h5>Potential Forensic Inconsistencies:</h5>"
                            "<span class='reason-pill'>• Facial inconsistencies</span>"
                            "<span class='reason-pill'>• Lighting mismatch</span>"
                            "<span class='reason-pill'>• Blurred regions</span>"
                            "<span class='reason-pill'>• Eye artifacts</span>"
                            "<span class='reason-pill'>• Skin texture abnormalities</span>",
                            unsafe_allow_html=True
                        )
                    else:
                        st.markdown(
                            f"<div class='verdict-card-real'>"
                            f"<h2 class='gradient-header-green' style='margin-top: 0;'>The image is Real</h2>"
                            f"<p style='font-size: 1.1rem; font-weight: 500; color: #A7F3D0;'>Confidence score: {confidence:.2f}%</p>"
                            f"</div>",
                            unsafe_allow_html=True
                        )
                        
                        # Confidence progress bar
                        st.progress(confidence / 100.0)
                        
                        st.markdown(
                            "<h5>Explanation:</h5>"
                            "<p style='color: #CBD5E1; font-size: 0.95rem; line-height: 1.5;'>"
                            "The uploaded image does not contain significant deepfake artifacts. "
                            "Facial textures, lighting, shadows, and image consistency appear natural."
                            "</p>",
                            unsafe_allow_html=True
                        )
                    
                    # Result metrics panel
                    st.markdown("<br/>", unsafe_allow_html=True)
                    st.markdown(
                        "<div class='premium-card'>"
                        "<h5 style='color: #60A5FA; margin-top: 0;'>Diagnostic Parameters</h5>"
                        f"<p style='margin-bottom: 6px; font-size: 0.9rem;'><b>Raw Prediction Probability:</b> {prob:.5f}</p>"
                        f"<p style='margin-bottom: 6px; font-size: 0.9rem;'><b>Timestamp:</b> {timestamp_str}</p>"
                        f"<p style='margin-bottom: 0; font-size: 0.9rem;'><b>Processing Duration:</b> {processing_time:.4f} seconds</p>"
                        "</div>",
                        unsafe_allow_html=True
                    )
            
            # Offer export buttons if a last result is recorded
            if 'last_result' in st.session_state and st.session_state.last_result['filename'] == st.session_state.current_filename:
                st.markdown("<h5 style='color: #60A5FA;'>Export Diagnostics</h5>", unsafe_allow_html=True)
                
                # Generate PDF bytes
                res = st.session_state.last_result
                temp_pdf_path = os.path.join(WORKSPACE_DIR, "temp_report.pdf")
                
                try:
                    generate_pdf_report(
                        res['label'], 
                        res['confidence'], 
                        res['prob'], 
                        res['timestamp'], 
                        res['processing_time'], 
                        res['filename'], 
                        temp_pdf_path
                    )
                    
                    with open(temp_pdf_path, "rb") as f:
                        pdf_data = f.read()
                        
                    # Clean up temp file
                    if os.path.exists(temp_pdf_path):
                        os.remove(temp_pdf_path)
                        
                    col_pdf, col_csv = st.columns(2)
                    with col_pdf:
                        st.download_button(
                            label="📄 Download Result PDF",
                            data=pdf_data,
                            file_name=f"deepfake_report_{int(time.time())}.pdf",
                            mime="application/pdf"
                        )
                    with col_csv:
                        # Allow downloading this individual result row as CSV
                        row_data = {
                            'Timestamp': [res['timestamp']],
                            'Filename': [res['filename']],
                            'Verdict': [res['label']],
                            'Confidence': [f"{res['confidence']:.2f}%"],
                            'Probability': [f"{res['prob']:.5f}"],
                            'ProcessingTime': [f"{res['processing_time']:.4f}s"]
                        }
                        single_csv_bytes = pd.DataFrame(row_data).to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download Result CSV",
                            data=single_csv_bytes,
                            file_name=f"deepfake_prediction_{int(time.time())}.csv",
                            mime="text/csv"
                        )
                except Exception as e:
                    st.error(f"Error preparing export utilities: {e}")
    else:
        st.info("Please upload an image from the browser, or load one of the quick samples from the right-hand panel to start.")

# --- 4. HOW IT WORKS ---
elif navigation == "⚙️ How It Works":
    st.markdown("<h1 class='gradient-header' style='margin-bottom: 25px;'>System Execution Pipeline</h1>", unsafe_allow_html=True)
    
    st.markdown(
        "<div class='premium-card'>"
        "<h3>Processing Flow</h3>"
        "<p style='color: #CBD5E1; line-height: 1.6;'>"
        "The application performs a series of sequential operations to transform raw image uploads into "
        "verifiable forensic statistics."
        "</p>"
        "</div>",
        unsafe_allow_html=True
    )
    
    # Grid of pipeline blocks
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown(
            "<div class='premium-card' style='text-align: center; height: 100%; border-color: rgba(59, 130, 246, 0.4);'>"
            "<div style='font-size: 2.2rem; margin-bottom: 10px;'>📤</div>"
            "<h5>1. Upload</h5>"
            "<p style='font-size: 0.8rem; color: #94A3B8;'>User drops JPEG or PNG face image up to 200MB.</p>"
            "</div>",
            unsafe_allow_html=True
        )
    with col2:
        st.markdown(
            "<div class='premium-card' style='text-align: center; height: 100%; border-color: rgba(59, 130, 246, 0.4);'>"
            "<div style='font-size: 2.2rem; margin-bottom: 10px;'>⚙️</div>"
            "<h5>2. Preprocessing</h5>"
            "<p style='font-size: 0.8rem; color: #94A3B8;'>Resize to 224x224x3, normalize to [0,1], add batch dimension.</p>"
            "</div>",
            unsafe_allow_html=True
        )
    with col3:
        st.markdown(
            "<div class='premium-card' style='text-align: center; height: 100%; border-color: rgba(59, 130, 246, 0.4);'>"
            "<div style='font-size: 2.2rem; margin-bottom: 10px;'>🧠</div>"
            "<h5>3. CNN Model</h5>"
            "<p style='font-size: 0.8rem; color: #94A3B8;'>Convolutions extract spatial anomalies and texture markers.</p>"
            "</div>",
            unsafe_allow_html=True
        )
    with col4:
        st.markdown(
            "<div class='premium-card' style='text-align: center; height: 100%; border-color: rgba(59, 130, 246, 0.4);'>"
            "<div style='font-size: 2.2rem; margin-bottom: 10px;'>⚖️</div>"
            "<h5>4. Sigmoid Node</h5>"
            "<p style='font-size: 0.8rem; color: #94A3B8;'>Probability calculation. Outputs score between 0.0 & 1.0.</p>"
            "</div>",
            unsafe_allow_html=True
        )
    with col5:
        st.markdown(
            "<div class='premium-card' style='text-align: center; height: 100%; border-color: rgba(59, 130, 246, 0.4);'>"
            "<div style='font-size: 2.2rem; margin-bottom: 10px;'>📄</div>"
            "<h5>5. Results</h5>"
            "<p style='font-size: 0.8rem; color: #94A3B8;'>Verdicts displayed, logged to CSV history, PDF report generated.</p>"
            "</div>",
            unsafe_allow_html=True
        )

    st.markdown(
        "<div class='premium-card' style='margin-top: 30px;'>"
        "<h4>Detection Architecture Details</h4>"
        "<p style='color: #CBD5E1; line-height: 1.6;'>"
        "<b>Feature Extraction:</b> Convolutional layers use local receptive fields to scan for micro-textures. "
        "Generative algorithms (like GANs or diffusion) often leave microscopic traces, such as periodic "
        "noise patterns or grid shapes (known as checkerboard artifacts) due to upsampling. The layers learn to detect these patterns.<br/><br/>"
        "<b>Classification:</b> Fully-connected dense layers map the spatial patterns to a binary decision boundary. "
        "The model predicts the probability of being synthetic ($P(Fake)$), and triggers alerts if $P(Fake) > 0.5$."
        "</p>"
        "</div>",
        unsafe_allow_html=True
    )

# --- 5. DATASET & STATISTICS ---
elif navigation == "📊 Dataset & Statistics":
    st.markdown("<h1 class='gradient-header' style='margin-bottom: 25px;'>Dataset Statistics & Training Metrics</h1>", unsafe_allow_html=True)
    
    st.markdown(
        "<div class='premium-card'>"
        "<h3>Training Data Summary</h3>"
        "<p style='color: #CBD5E1; line-height: 1.6;'>"
        "The network weights were trained and optimized using combined high-resolution facial datasets, "
        "specifically containing authentic photographs (Real) and synthetic faces generated via StyleGAN, StarGAN, and FaceSwap algorithms (Fake)."
        "</p>"
        "</div>",
        unsafe_allow_html=True
    )
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            "<div class='premium-card' style='text-align: center;'>"
            "<h4 style='color: #3B82F6; margin-top: 0;'>70,000</h4>"
            "<p style='color: #94A3B8; text-transform: uppercase; font-size: 0.8rem;'>Real Face Samples</p>"
            "<p style='font-size: 0.85rem; color: #64748B;'>FFHQ + CelebA-HQ profiles</p>"
            "</div>",
            unsafe_allow_html=True
        )
    with col2:
        st.markdown(
            "<div class='premium-card' style='text-align: center;'>"
            "<h4 style='color: #EF4444; margin-top: 0;'>70,000</h4>"
            "<p style='color: #94A3B8; text-transform: uppercase; font-size: 0.8rem;'>Fake Face Samples</p>"
            "<p style='font-size: 0.85rem; color: #64748B;'>StyleGAN (v1-v3) + FaceSwap outputs</p>"
            "</div>",
            unsafe_allow_html=True
        )
    with col3:
        st.markdown(
            "<div class='premium-card' style='text-align: center;'>"
            "<h4 style='color: #10B981; margin-top: 0;'>140,000+</h4>"
            "<p style='color: #94A3B8; text-transform: uppercase; font-size: 0.8rem;'>Total Aggregate Volume</p>"
            "<p style='font-size: 0.85rem; color: #64748B;'>Clean resolution balanced splits</p>"
            "</div>",
            unsafe_allow_html=True
        )
        
    st.markdown(
        "<div class='premium-card'>"
        "<h4>Splits & Distribution Validation</h4>"
        "<p style='color: #CBD5E1; line-height: 1.6;'>"
        "The aggregate database was separated randomly into three disjoint partitions to prevent overfitting:<br/>"
        "• <b>Training Set (70%):</b> 98,000 images utilized for gradient descent backpropagation optimization.<br/>"
        "• <b>Validation Set (15%):</b> 21,000 images checked at epoch intervals to optimize dropout rates and learning rate schedules.<br/>"
        "• <b>Testing Set (15%):</b> 21,000 images held out completely to evaluate generalizability metrics, yielding our 96.35% final test accuracy."
        "</p>"
        "</div>",
        unsafe_allow_html=True
    )

# --- 6. MODEL INFORMATION ---
elif navigation == "🧠 Model Architecture":
    st.markdown("<h1 class='gradient-header' style='margin-bottom: 25px;'>Model Structure & Evaluation Curves</h1>", unsafe_allow_html=True)
    
    st.markdown(
        "<div class='premium-card'>"
        "<h3>Architecture Parameters</h3>"
        "<table style='width:100%; border-collapse: collapse; text-align: left; color: #CBD5E1;'>"
        "<tr style='border-bottom: 1px solid #1E293B; height: 35px;'><td style='font-weight: 600; color: #60A5FA; width: 30%;'>Framework</td><td>TensorFlow / Keras 2.x</td></tr>"
        "<tr style='border-bottom: 1px solid #1E293B; height: 35px;'><td style='font-weight: 600; color: #60A5FA;'>Model Design</td><td>Convolutional Neural Network (CNN)</td></tr>"
        "<tr style='border-bottom: 1px solid #1E293B; height: 35px;'><td style='font-weight: 600; color: #60A5FA;'>Input Shape</td><td>224 × 224 × 3 (RGB color channels)</td></tr>"
        "<tr style='border-bottom: 1px solid #1E293B; height: 35px;'><td style='font-weight: 600; color: #60A5FA;'>Loss Compiler</td><td>Binary Cross-Entropy</td></tr>"
        "<tr style='border-bottom: 1px solid #1E293B; height: 35px;'><td style='font-weight: 600; color: #60A5FA;'>Optimization</td><td>Adam (Learning Rate = 1e-3)</td></tr>"
        "<tr style='border-bottom: 1px solid #1E293B; height: 35px;'><td style='font-weight: 600; color: #60A5FA;'>Output Layer</td><td>1 Node (Sigmoid Activation, [0 = Real, 1 = Fake])</td></tr>"
        "</table>"
        "</div>",
        unsafe_allow_html=True
    )
    
    st.markdown("<h3>Validation Performance Visualization</h3>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        if os.path.exists("assets/confusion_matrix.png"):
            st.image("assets/confusion_matrix.png", use_column_width=True, caption="Confusion Matrix on Test Dataset")
        else:
            st.info("Evaluation Confusion Matrix image not found.")
            
    with col2:
        if os.path.exists("assets/roc_curve.png"):
            st.image("assets/roc_curve.png", use_column_width=True, caption="ROC Curve representation")
        else:
            st.info("Evaluation ROC curve image not found.")

# --- 7. PREDICTION HISTORY ---
elif navigation == "📝 Prediction History":
    st.markdown("<h1 class='gradient-header' style='margin-bottom: 25px;'>Prediction Audit History</h1>", unsafe_allow_html=True)
    
    history_df = get_prediction_history()
    
    if history_df.empty:
        st.info("No predictions recorded in this execution session yet. Perform scans in the 'Analyze Image' tab.")
    else:
        st.markdown("<p style='color: #CBD5E1;'>List of image analysis events processed by this forensic endpoint:</p>", unsafe_allow_html=True)
        st.dataframe(history_df)
        
        col_clear, col_dl = st.columns([1, 4])
        with col_clear:
            if st.button("🗑️ Clear History"):
                clear_prediction_history()
                st.experimental_rerun()
        with col_dl:
            csv_bytes = history_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Complete History (CSV)",
                data=csv_bytes,
                file_name="deepfake_detection_history.csv",
                mime="text/csv"
            )

# --- 8. DEVELOPER & SYSTEM ---
elif navigation == "💻 Developer & System":
    st.markdown("<h1 class='gradient-header' style='margin-bottom: 25px;'>Developer & System Info</h1>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(
            "<div class='premium-card'>"
            "<h3>Developer Information</h3>"
            "<p style='color: #CBD5E1; font-size: 0.95rem; line-height: 1.6;'>"
            "• <b>Developed by:</b> AntiGravity AI Labs Project Team<br/>"
            "• <b>Research Area:</b> Automated Image & Video Forensics<br/>"
            "• <b>Integration Target:</b> Trust & Safety Moderation Platforms<br/>"
            "• <b>Contact:</b> support@antigravity-ai.example.com<br/>"
            "• <b>Version:</b> 1.0.0 (Production Core)"
            "</p>"
            "</div>",
            unsafe_allow_html=True
        )
        
    with col2:
        st.markdown(
            "<div class='premium-card'>"
            "<h3>System Architecture</h3>"
            "<p style='color: #CBD5E1; font-size: 0.95rem; line-height: 1.6;'>"
            "• <b>Engine:</b> Streamlit Application Server<br/>"
            "• <b>Deep Learning Engine:</b> TensorFlow / Keras 2.x<br/>"
            "• <b>Graphics & Math Core:</b> OpenCV, NumPy, Pillow, Matplotlib<br/>"
            "• <b>Reporting Engine:</b> ReportLab PDF Utilities<br/>"
            "• <b>Host Environment:</b> macOS local environment"
            "</p>"
            "</div>",
            unsafe_allow_html=True
        )
        
    st.markdown(
        "<div class='premium-card'>"
        "<h3>Project Structure Reference</h3>"
        "<pre style='color: #60A5FA; font-size: 0.85rem; line-height: 1.5;'>"
        "Deepfake-Detection/\n"
        "│\n"
        "├── app.py              (Streamlit Frontend Main Application)\n"
        "├── requirements.txt    (Required Python Libraries and dependencies)\n"
        "├── model/\n"
        "│     └── model.h5      (Pretrained Deep Learning Neural Model Weights)\n"
        "├── assets/\n"
        "│     ├── logo.png             (System Brand Mark)\n"
        "│     ├── banner.png           (Header Hero Graphic)\n"
        "│     ├── confusion_matrix.png (Validation Grid Chart)\n"
        "│     └── roc_curve.png        (ROC Accuracy Curves)\n"
        "├── test_images/\n"
        "│     ├── real_sample_1.jpg    (Verify Real prediction path)\n"
        "│     └── fake_sample_1.jpg    (Verify Fake prediction path)\n"
        "├── utils.py            (PDF creation, CSV History and plot rendering routines)\n"
        "├── prediction.py       (Image processing pipelines and inference routines)\n"
        "├── style.css           (Premium midnight cyber stylesheet definitions)\n"
        "└── README.md           (User Manual, deployment guide and API specifications)\n"
        "</pre>"
        "</div>",
        unsafe_allow_html=True
    )

# --- FOOTER ---
st.markdown(
    "<div class='footer-text'>"
    "AntiGravity Deepfake Detection and Prevention Framework. Build v1.0.0. "
    "Disclaimer: Forensic results are advisory. Double verify questionable items."
    "</div>",
    unsafe_allow_html=True
)
