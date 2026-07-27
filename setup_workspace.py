import os
import shutil
import sys

# Define base paths
WORKSPACE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(WORKSPACE_DIR, 'assets')
TEST_IMAGES_DIR = os.path.join(WORKSPACE_DIR, 'test_images')
MODEL_DIR = os.path.join(WORKSPACE_DIR, 'model')

# Artifact sources
ARTIFACT_DIR = "/Users/shashankj/.gemini/antigravity-ide/brain/235f4e0d-753f-4091-98b3-33ebf48fb8ac"
logo_src = os.path.join(ARTIFACT_DIR, "deepfake_logo_1784879117048.png")
banner_src = os.path.join(ARTIFACT_DIR, "deepfake_banner_1784879132397.png")
real_src = os.path.join(ARTIFACT_DIR, "real_face_1784879182501.png")
fake_src = os.path.join(ARTIFACT_DIR, "fake_face_1784879213004.png")

def main():
    print("=== Initializing Workspace Directories ===")
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(TEST_IMAGES_DIR, exist_ok=True)
    os.makedirs(MODEL_DIR, exist_ok=True)
    print("Directories verified.")

    print("\n=== Copying Assets & Test Images ===")
    
    # Copy Logo
    if os.path.exists(logo_src):
        shutil.copy(logo_src, os.path.join(ASSETS_DIR, "logo.png"))
        print("Copied logo.png")
    else:
        print(f"Warning: Logo source not found at {logo_src}")

    # Copy Banner
    if os.path.exists(banner_src):
        shutil.copy(banner_src, os.path.join(ASSETS_DIR, "banner.png"))
        print("Copied banner.png")
    else:
        print(f"Warning: Banner source not found at {banner_src}")

    # Copy Real sample
    if os.path.exists(real_src):
        shutil.copy(real_src, os.path.join(TEST_IMAGES_DIR, "real_sample_1.jpg"))
        print("Copied real_sample_1.jpg")
    else:
        print(f"Warning: Real face source not found at {real_src}")

    # Copy Fake sample
    if os.path.exists(fake_src):
        shutil.copy(fake_src, os.path.join(TEST_IMAGES_DIR, "fake_sample_1.jpg"))
        print("Copied fake_sample_1.jpg")
    else:
        print(f"Warning: Fake face source not found at {fake_src}")

    print("\n=== Pre-generating Evaluation Charts ===")
    try:
        from utils import generate_model_evaluation_plots
        generate_model_evaluation_plots()
        print("Saved confusion matrix and ROC curves in assets.")
    except Exception as e:
        print(f"Error generating evaluation plots: {e}")

    print("\n=== Bootstrapping default CNN weights (model.h5) ===")
    try:
        from prediction import get_model
        model = get_model()
        print(f"Model initialized and saved at: {os.path.join(MODEL_DIR, 'model.h5')}")
    except Exception as e:
        print(f"Error bootstrapping model weights: {e}")

    print("\nWorkspace setup completed successfully!")

if __name__ == "__main__":
    main()
