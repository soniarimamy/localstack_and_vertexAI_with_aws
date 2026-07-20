"""Evaluation job : mesure la qualité du modèle sauvegardé sur S3, sur le jeu de test.

Utilise le même split (random_state) que train.py pour évaluer sur des exemples
non vus pendant l'entraînement.
"""
import joblib
from sklearn.metrics import accuracy_score, classification_report

from s3_utils import s3_client, BUCKET
from train import MODEL_KEY, load_dataset, split_dataset


def main():
    df = load_dataset()
    _, X_test, _, y_test = split_dataset(df)

    s3_client().download_file(BUCKET, MODEL_KEY, "sentiment_model.joblib")
    model = joblib.load("sentiment_model.joblib")

    y_pred = model.predict(X_test)
    print(f"Accuracy: {accuracy_score(y_test, y_pred):.2f}")
    print(classification_report(y_test, y_pred, zero_division=0))


if __name__ == "__main__":
    main()
