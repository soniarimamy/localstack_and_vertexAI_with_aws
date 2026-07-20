"""Training job : entraîne un classifieur de sentiment (good/bad/neutral) sur dataset.csv.

Reproduit le pattern d'un vrai service cloud (SageMaker/Vertex AI) : les données
sources et le modèle entraîné transitent uniquement par le bucket S3 (ici émulé
par LocalStack), pas par un stockage local persistant.
"""
import io
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from s3_utils import s3_client, BUCKET

DATASET_KEY = "dataset.csv"
MODEL_KEY = "model/sentiment_model.joblib"
RANDOM_STATE = 42
TEST_SIZE = 0.3


def load_dataset():
    obj = s3_client().get_object(Bucket=BUCKET, Key=DATASET_KEY)
    return pd.read_csv(io.BytesIO(obj["Body"].read()))


def split_dataset(df):
    return train_test_split(
        df["text"], df["sentiment"],
        test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=df["sentiment"],
    )


def main():
    df = load_dataset()
    X_train, _, y_train, _ = split_dataset(df)

    model = Pipeline([
        ("tfidf", TfidfVectorizer()),
        ("clf", LogisticRegression(max_iter=1000)),
    ])
    model.fit(X_train, y_train)

    joblib.dump(model, "sentiment_model.joblib")
    s3_client().upload_file("sentiment_model.joblib", BUCKET, MODEL_KEY)
    print(f"Modèle entraîné sur {len(X_train)} exemples -> s3://{BUCKET}/{MODEL_KEY}")


if __name__ == "__main__":
    main()
