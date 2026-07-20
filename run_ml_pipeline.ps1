$ErrorActionPreference = "Stop"

$env:AWS_ACCESS_KEY_ID = "test"
$env:AWS_SECRET_ACCESS_KEY = "test"
$env:AWS_DEFAULT_REGION = "us-east-1"
$env:AWS_REQUEST_CHECKSUM_CALCULATION = "when_required"
$env:AWS_RESPONSE_CHECKSUM_VALIDATION = "when_required"

$Endpoint = "http://localhost:4566"
$Bucket = "mon-bucket"

# Dataset source dans le bucket S3 (équivalent du Data Lake d'un vrai projet cloud)
aws --endpoint-url=$Endpoint s3 mb "s3://$Bucket" 2>$null
aws --endpoint-url=$Endpoint s3 cp dataset.csv "s3://$Bucket/"

Set-Location ml

Write-Host "== Training =="
python train.py

Write-Host "== Evaluation =="
python evaluate.py

Write-Host "== Prediction =="
python predict.py "Le support technique est vraiment excellent"
python predict.py "Je suis très déçu par ce produit"
python predict.py "Le colis a été livré à l'adresse indiquée"

Set-Location ..
