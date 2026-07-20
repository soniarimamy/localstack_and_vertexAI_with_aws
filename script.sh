#!/bin/bash
set -e

export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_DEFAULT_REGION=us-east-1
export AWS_REQUEST_CHECKSUM_CALCULATION=when_required
export AWS_RESPONSE_CHECKSUM_VALIDATION=when_required

ENDPOINT="http://localhost:4566"
BUCKET="mon-bucket"

# Créer un bucket S3
aws --endpoint-url=$ENDPOINT s3 mb s3://$BUCKET

# Envoyer un fichier dans le bucket
aws --endpoint-url=$ENDPOINT s3 cp dataset.csv s3://$BUCKET/

# Lister le contenu du bucket
aws --endpoint-url=$ENDPOINT s3 ls s3://$BUCKET/
