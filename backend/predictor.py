from joblib import load
from pathlib import Path
import pandas as pd

from backend.url_analyzer import analyze_url

MODEL_PATH = Path(__file__).resolve().parents[1]/"models" / "Phishing_model.joblib"
model = load(MODEL_PATH)

def predict_url(url):
    features = analyze_url(url)
    features_df = pd.DataFrame([features])

    prediction = model.predict(features_df)[0]
    label = "Phishing" if prediction == 1 else "Legitimate"
    probabilities = model.predict_proba(features_df)[0]
    confidence = max(probabilities)
    phishing_probability = probabilities[
        list(model.classes_).index(1)
    ]

    return {
        "url" : url,
        "prediction" : int(prediction),
        "label" : label,
        "confidence" : float(confidence),
        "indicators" : features,
        "phishing_probability": float(phishing_probability)
    }