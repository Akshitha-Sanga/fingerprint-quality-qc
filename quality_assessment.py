import cv2
import numpy as np

def assess_fingerprint_quality(image):
    # Convert image to grayscale for analysis
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # 1. Measure Sharpness / Blur (Laplacian Variance)
    blur_score = cv2.Laplacian(gray, cv2.CV_64F).var()
    blur_pass = blur_score >= 3.0  

    # 2. Measure Average Brightness
    # TIGHTENED RANGE: Ideal is ~120-130. Below 70 is visibly dark.
    brightness_score = np.mean(gray)
    brightness_pass = 70.0 <= brightness_score <= 200.0  

    # 3. Measure Glare (Percentage of near-white overexposed pixels)
    glare_pixels = np.sum(gray > 240)
    total_pixels = gray.size
    glare_score = (glare_pixels / total_pixels) * 100
    glare_pass = glare_score < 10.0  

    # ---------------------------------------------------------
    # DYNAMIC SCORING SYSTEM
    # ---------------------------------------------------------
    score = 100
    reasons = []

    # Blur penalty
    if not blur_pass:
        score -= 40
        reasons.append("Image is too blurry")

    # Brightness penalty
    if brightness_score < 70.0:
        score -= 35
        reasons.append(f"Image is too dark ({brightness_score:.1f})")
    elif brightness_score > 200.0:
        score -= 35
        reasons.append(f"Image is overexposed ({brightness_score:.1f})")

    # Glare penalty
    if not glare_pass:
        score -= 25
        reasons.append("Excessive glare detected")

    # Overall Status Decision
    status = "PASS" if (score >= 60 and blur_pass and brightness_pass and glare_pass) else "REJECTED"
    reason_str = ", ".join(reasons) if reasons else "Optimal quality"

    return {
        "status": status,
        "score": max(0, score),
        "reason": reason_str,
        "metrics": {
            "blur_score": blur_score,
            "blur_pass": blur_pass,
            "brightness_score": brightness_score,
            "brightness_pass": brightness_pass,
            "glare_score": glare_score,
            "glare_pass": glare_pass,
        }
    }