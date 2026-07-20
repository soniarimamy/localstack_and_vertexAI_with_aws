"""Prediction (inference) : prédit le sentiment d'un texte via le modèle stocké sur S3.

Simule l'appel à un endpoint de prédiction temps réel (SageMaker endpoint /
Vertex AI online prediction), mais en local via LocalStack.
"""
import sys
import joblib

from s3_utils import s3_client, BUCKET
from train import MODEL_KEY


def main():
    text = " ".join(sys.argv[1:]) or "Ce service est vraiment excellent"

    s3_client().download_file(BUCKET, MODEL_KEY, "sentiment_model.joblib")
    model = joblib.load("sentiment_model.joblib")

    sentiment = model.predict([text])[0]
    print(f"Texte : {text!r}\nSentiment prédit : {sentiment}")


if __name__ == "__main__":
    main()
