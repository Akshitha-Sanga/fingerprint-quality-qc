import streamlit as st
import cv2
import numpy as np
from quality_assessment import assess_fingerprint_quality

# Page Configuration
st.set_page_config(page_title="Fingerprint Quality Gate", layout="wide")

st.title("🖐️ Contactless Fingerprint Quality Gate")
st.write("Upload a fingerprint image below to evaluate its quality before processing.")

# ---------------------------------------------------------
# 1. FILE UPLOADER
# ---------------------------------------------------------
uploaded_file = st.file_uploader(
    "Choose a fingerprint image (JPG, JPEG, PNG)...", 
    type=["jpg", "jpeg", "png"]
)

# ---------------------------------------------------------
# 2. PROCESS AND DISPLAY RESULTS
# ---------------------------------------------------------
if uploaded_file is not None:
    # Convert uploaded file to OpenCV image format
    file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    # Display image and assessment side-by-side
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Uploaded Image")
        # Fixed deprecation warning by using use_container_width
        st.image(image, channels="BGR", use_container_width=True)

    with col2:
        st.subheader("Quality Assessment Results")
        
        # Run quality assessment logic
        results = assess_fingerprint_quality(image)

        # Show Overall Pass/Reject Status
        if results["status"] == "PASS":
            st.success(f"### Status: PASS ✅ (Score: {results['score']}/100)")
        else:
            st.error(f"### Status: REJECTED ❌ (Score: {results['score']}/100)")
            st.warning(f"**Reason:** {results['reason']}")

        st.divider()

        # Display Detailed Metric Breakdown
        st.write("### Detailed Metrics:")
        
        # Blur check
        if results["metrics"]["blur_pass"]:
            st.write(f"✅ **Sharpness (Blur):** PASS ({results['metrics']['blur_score']:.1f})")
        else:
            st.write(f"❌ **Sharpness (Blur):** FAIL (Too blurry - Score: {results['metrics']['blur_score']:.1f})")

        # Brightness check
        if results["metrics"]["brightness_pass"]:
            st.write(f"✅ **Brightness:** PASS ({results['metrics']['brightness_score']:.1f})")
        else:
            st.write(f"❌ **Brightness:** FAIL (Poor lighting - Score: {results['metrics']['brightness_score']:.1f})")

        # Glare check
        if results["metrics"]["glare_pass"]:
            st.write(f"✅ **Glare/Reflection:** PASS ({results['metrics']['glare_score']:.1f}%)")
        else:
            st.write(f"❌ **Glare/Reflection:** FAIL (Excessive glare - Score: {results['metrics']['glare_score']:.1f}%)")

else:
    st.info("👆 Please upload an image above using the 'Browse files' button.")