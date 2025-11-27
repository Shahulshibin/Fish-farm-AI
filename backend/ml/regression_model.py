import pandas as pd
from sklearn.linear_model import LinearRegression
import pickle
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "fish_growth.csv")
MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "model")
MODEL_PATH = os.path.join(MODEL_DIR, "growth_model.pkl")


def train_growth_model():
    """Train the growth model from fish_growth.csv and save it."""
    df = pd.read_csv(DATA_PATH)

    X = df[["temperature", "ph", "food_amount"]]
    y = df["growth_rate"]

    model = LinearRegression()
    model.fit(X, y)

    os.makedirs(MODEL_DIR, exist_ok=True)
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)

    return "Growth model trained & saved!"


def _load_model():
    """Load trained model, training it first if it doesn't exist."""
    if not os.path.exists(MODEL_PATH):
        train_growth_model()

    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)
    return model


def predict_growth(temperature, ph, food_amount):
    """Predict growth rate given input parameters."""
    model = _load_model()
    prediction = model.predict([[temperature, ph, food_amount]])
    return float(prediction[0])
