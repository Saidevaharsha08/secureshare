import numpy as np

try:
    from sklearn.ensemble import IsolationForest
    
    # Pre-train isolation forest on baseline normal transfer data
    # Feature 1: File size in bytes (normal range 1KB - 10MB)
    # Feature 2: Device flag (0: recognized trusted, 1: new/unknown)
    normal_data = np.array([
        [1024, 0], [5000, 0], [20000, 0], [50000, 0], [100000, 0],
        [500000, 0], [1000000, 0], [2000000, 0], [5000000, 0],
        [2000, 0], [15000, 0], [80000, 0], [250000, 0], [1200000, 0],
        [3000, 1], [10000, 1], [50000, 1]
    ])
    model = IsolationForest(contamination=0.1, random_state=42)
    model.fit(normal_data)
    HAS_SKLEARN = True
except Exception as e:
    HAS_SKLEARN = False

def detect_anomaly(file_size, device_flag):
    """
    Detects security anomalies using AI Isolation Forest or rule-based fallback.
    Returns True if an anomaly is detected, False otherwise.
    """
    if HAS_SKLEARN:
        try:
            sample = np.array([[file_size, device_flag]])
            prediction = model.predict(sample)
            return bool(prediction[0] == -1)
        except Exception:
            pass

    # Heuristic fallback if scikit-learn model fails or is unavailable
    # Suspicious if file size exceeds 50MB or unknown device sending huge file (>10MB)
    if file_size > 50 * 1024 * 1024:
        return True
    if device_flag == 1 and file_size > 10 * 1024 * 1024:
        return True
    return False