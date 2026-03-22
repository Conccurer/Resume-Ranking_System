import joblib
import os
import numpy as np

BASE_PATH = os.path.join(os.path.dirname(__file__), "..", "models")

# Load scaler
scaler = joblib.load(os.path.join(BASE_PATH, "scaler.pkl"))

# Load ensemble dictionary
ensemble = joblib.load(os.path.join(BASE_PATH, "ensemble.pkl"))

linear = ensemble["linear"]
rf = ensemble["rf"]
mlp = ensemble["mlp"]
weights = ensemble["weights"]

def predict_all(features):
    features_scaled = scaler.transform([features])

    return {
        "linear": float(linear.predict(features_scaled)[0]),
        "rf": float(rf.predict(features_scaled)[0]),
        "mlp": float(mlp.predict(features_scaled)[0])
    }


def predict_all_with_debug(features):
    features_scaled = scaler.transform([features])

    model_scores = {
        "linear": float(linear.predict(features_scaled)[0]),
        "rf": float(rf.predict(features_scaled)[0]),
        "mlp": float(mlp.predict(features_scaled)[0]),
    }

    scaled_array = features_scaled[0]
    raw_array = np.asarray(features)

    return {
        "model_scores": model_scores,
        "feature_summary": {
            "feature_count": int(raw_array.shape[0]),
            "raw_min": float(raw_array.min()),
            "raw_max": float(raw_array.max()),
            "scaled_min": float(scaled_array.min()),
            "scaled_max": float(scaled_array.max()),
        },
        "tail_features": {
            "raw": {
                "semantic_similarity": float(raw_array[1152]),
                "skill_overlap": float(raw_array[1153]),
                "jd_length_norm": float(raw_array[1154]),
                "resume_length_norm": float(raw_array[1155]),
            },
            "scaled": {
                "semantic_similarity": float(scaled_array[1152]),
                "skill_overlap": float(scaled_array[1153]),
                "jd_length_norm": float(scaled_array[1154]),
                "resume_length_norm": float(scaled_array[1155]),
            },
            "scaler_stats": {
                "semantic_similarity": {
                    "mean": float(scaler.mean_[1152]),
                    "scale": float(scaler.scale_[1152]),
                },
                "skill_overlap": {
                    "mean": float(scaler.mean_[1153]),
                    "scale": float(scaler.scale_[1153]),
                },
                "jd_length_norm": {
                    "mean": float(scaler.mean_[1154]),
                    "scale": float(scaler.scale_[1154]),
                },
                "resume_length_norm": {
                    "mean": float(scaler.mean_[1155]),
                    "scale": float(scaler.scale_[1155]),
                },
            },
        },
    }

def ensemble_predict(model_scores):
    return (
        weights["linear"] * model_scores["linear"] +
        weights["rf"] * model_scores["rf"] +
        weights["mlp"] * model_scores["mlp"]
    )
