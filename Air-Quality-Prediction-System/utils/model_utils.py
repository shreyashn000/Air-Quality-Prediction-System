import pickle

import os

def load_model():
    path = os.path.join("model", "aqi_prediction_model.pkl")
    if not os.path.exists(path):
        raise FileNotFoundError("Model file not found. Check path.")
    
    with open(path, "rb") as f:
        return pickle.load(f)

def predict_aqi(model, features):
    return model.predict(features)[0]

def get_feature_importance(model):
    try:
        return model.feature_importances_
    except:
        return None