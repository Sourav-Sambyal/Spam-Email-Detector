from pathlib import Path
import joblib

MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "spam_model.joblib"


class SpamPredictor:
    def __init__(self, model_path=MODEL_PATH):
        self.model = joblib.load(model_path)

    def predict(self, text: str) -> dict:
        label = str(self.model.predict([text])[0])
        probabilities = self.model.predict_proba([text])[0]
        classes = list(self.model.classes_)
        spam_probability = float(probabilities[classes.index("spam")])
        return {"label": label, "spam_probability": spam_probability,
                "ham_probability": 1.0 - spam_probability}
