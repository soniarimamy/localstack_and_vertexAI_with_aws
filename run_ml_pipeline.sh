#!/bin/bash
set -e

export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_DEFAULT_REGION=us-east-1
export AWS_REQUEST_CHECKSUM_CALCULATION=when_required
export AWS_RESPONSE_CHECKSUM_VALIDATION=when_required

ENDPOINT="http://localhost:4566"
BUCKET="mon-bucket"

# Dataset source dans le bucket S3 (équivalent du Data Lake d'un vrai projet cloud)
aws --endpoint-url=$ENDPOINT s3 mb s3://$BUCKET 2>/dev/null || true
aws --endpoint-url=$ENDPOINT s3 cp dataset.csv s3://$BUCKET/

cd ml

echo "== Training =="
python3 train.py

echo "== Evaluation =="
python3 evaluate.py

echo "== Prediction =="
python3 predict.py "Le support technique est vraiment excellent"
python3 predict.py "Je suis très déçu par ce produit"
python3 predict.py "Le colis a été livré à l'adresse indiquée"
