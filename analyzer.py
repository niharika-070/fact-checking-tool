from PIL import Image
import pytesseract
import re
import io
import json

# SET THIS PATH CORRECTLY
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


# -----------------------------
# CHART TYPE DETECTION (OCR)
# -----------------------------
def detect_chart_type(image_bytes):
    image = Image.open(io.BytesIO(image_bytes))
    text = pytesseract.image_to_string(image).lower()

    if "year" in text or "time" in text:
        return "line"
    return "bar"


# -----------------------------
# TRUNCATED AXIS DETECTION
# -----------------------------
def detect_truncated_axis(image_bytes):
    import cv2
    import numpy as np
    from PIL import Image
    import io

    image = Image.open(io.BytesIO(image_bytes)).convert("L")
    img = np.array(image)

    h, w = img.shape

    # Focus on LEFT-MIDDLE region (avoid labels)
    roi = img[int(h*0.2):int(h*0.9), :int(w*0.3)]

    # Detect edges (data presence)
    edges = cv2.Canny(roi, 50, 150)

    # Count edge pixels row-wise
    row_activity = np.sum(edges, axis=1)

    # Normalize
    threshold = np.max(row_activity) * 0.2

    # Find first row where data appears
    for i, val in enumerate(row_activity):
        if val > threshold:
            first_data_row = i
            break
    else:
        return False

    # 🚨 KEY LOGIC
    # If data starts too high → truncated
    if first_data_row < (h * 0.3):
        return True   # misleading
    else:
        return False  # correct

def detect_cherry_picking(image_bytes):
    from PIL import Image
    import pytesseract
    import re
    import io

    image = Image.open(io.BytesIO(image_bytes))
    text = pytesseract.image_to_string(image)

    years = re.findall(r'\b20\d{2}\b', text)
    years = sorted(list(set(years)))

    # ❗ REAL RULE
    if len(years) >= 4:
        return False  # enough data → not cherry-picked

    if len(years) > 0:
        return True  # few years → cherry-picked

    return False

def detect_bar_truncation(image_bytes):
    import cv2
    import numpy as np
    from PIL import Image
    import io

    image = Image.open(io.BytesIO(image_bytes)).convert("L")
    img = np.array(image)

    h, w = img.shape

    # Focus center area (ignore labels)
    roi = img[int(h*0.2):int(h*0.9), int(w*0.2):int(w*0.8)]

    edges = cv2.Canny(roi, 50, 150)

    # Column-wise activity (bars are vertical)
    col_activity = np.sum(edges, axis=0)

    threshold = np.max(col_activity) * 0.3

    bar_heights = []

    for col in range(edges.shape[1]):
        if col_activity[col] > threshold:
            column_pixels = edges[:, col]

            # Find first active pixel (top of bar)
            for i, val in enumerate(column_pixels):
                if val > 0:
                    bar_heights.append(i)
                    break

    if not bar_heights:
        return False

    avg_top = np.mean(bar_heights)

    # Normalize (important)
    normalized_top = avg_top / edges.shape[0]
    print("Bar top position (normalized):", normalized_top)
    # 🚨 STRONGER RULE
    if normalized_top < 0.35:
        return True   # misleading
    else:
        return False  # correct
    

# -----------------------------
# MAIN ANALYSIS
# -----------------------------
def analyze_chart(image_bytes):

    issues = []

    chart_type = detect_chart_type(image_bytes)
    is_truncated = detect_truncated_axis(image_bytes)
    is_cherry = detect_cherry_picking(image_bytes)

    # -------------------------
    if chart_type == "line":

        if is_truncated:
            issues.append("Truncated Y-axis in line chart")

        if is_cherry:
            issues.append("Cherry-picked timeline")

    elif chart_type == "bar":

        if detect_bar_truncation(image_bytes):
            issues.append("Truncated Y-axis in bar chart")
        # ❗ DO NOT apply cherry logic to bar
    # -------------------------

    severity = "low" if not issues else "high"

    return json.dumps({
        "issues": issues,
        "severity": severity,
        "chart_type": chart_type,
        "explanation": "Axis + timeline based validation applied."
    })