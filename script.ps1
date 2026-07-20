$ErrorActionPreference = "Stop"

$env:AWS_ACCESS_KEY_ID = "test"
$env:AWS_SECRET_ACCESS_KEY = "test"
$env:AWS_DEFAULT_REGION = "us-east-1"
$env:AWS_REQUEST_CHECKSUM_CALCULATION = "when_required"
$env:AWS_RESPONSE_CHECKSUM_VALIDATION = "when_required"

$Endpoint = "http://localhost:4566"
$Bucket = "mon-bucket"

# Créer un bucket S3
aws --endpoint-url=$Endpoint s3 mb "s3://$Bucket"

# Envoyer un fichier dans le bucket
aws --endpoint-url=$Endpoint s3 cp dataset.csv "s3://$Bucket/"

# Lister le contenu du bucket
aws --endpoint-url=$Endpoint s3 ls "s3://$Bucket/"
