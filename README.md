# Projet LocalStack & Vertex AI/SageMaker-like — Classification de sentiment

## Objectif

Ce projet reprend le projet [localstack](../localstack) (mêmes bases S3 + Filestash),
et y ajoute un pipeline de **classification de texte** (entraînement, évaluation,
prédiction) sur le dataset de sentiment, pour préparer un cours sur l'usage d'un
service de Machine Learning managé (Amazon SageMaker côté AWS, Vertex AI/Model Garden
côté Google Cloud) — mais exécuté ici en local via **LocalStack**.

Ici, on utilise le service **S3** pour :
1. Créer un bucket
2. Y envoyer (upload) un fichier
3. Lister le contenu du bucket

Tout se passe en local, aucune donnée n'est envoyée sur AWS.

Le fichier envoyé, [dataset.csv](dataset.csv), est un jeu de données pour l'analyse de
sentiment (colonnes `id,text,sentiment`, avec les catégories `good`, `bad`, `neutral`).

## Pourquoi "SageMaker-like" et pas du vrai SageMaker ?

Amazon SageMaker (l'équivalent AWS de Vertex AI/Model Garden) est réservé à
**LocalStack Pro** (licence payante) — voir [Points importants / pièges rencontrés](#points-importants--pièges-rencontrés).
Ce projet reproduit donc le **pattern conceptuel** d'un job ML cloud avec les
briques gratuites de LocalStack Community :

| Étape SageMaker/Vertex AI réel | Équivalent dans ce projet |
|---|---|
| Dataset dans un bucket S3 / GCS | `dataset.csv` dans `s3://mon-bucket/` (LocalStack) |
| Training job (calcul managé) | [ml/train.py](ml/train.py) : entraîne un modèle TF-IDF + régression logistique |
| Model Registry (artefact du modèle) | Modèle sauvegardé dans `s3://mon-bucket/model/sentiment_model.joblib` |
| Evaluation job | [ml/evaluate.py](ml/evaluate.py) : accuracy + rapport de classification sur un jeu de test |
| Endpoint de prédiction temps réel | [ml/predict.py](ml/predict.py) : charge le modèle depuis S3 et prédit un texte donné |

## Arborescence du projet

```
localstack_and_vertexAI_with_aws/
├── docker-compose.yml    # Configuration des conteneurs LocalStack + Filestash (viewer)
├── script.sh             # Script qui crée le bucket, upload et liste le fichier (Linux/macOS)
├── script.ps1            # Équivalent Windows (PowerShell) de script.sh
├── run_ml_pipeline.sh    # Orchestre bucket + upload + train + evaluate + predict (Linux/macOS)
├── run_ml_pipeline.ps1   # Équivalent Windows (PowerShell) de run_ml_pipeline.sh
├── requirements.txt      # Dépendances Python du pipeline ML
├── dataset.csv           # Dataset CSV (analyse de sentiment) envoyé dans le bucket S3
├── ml/
│   ├── s3_utils.py       # Client S3 (boto3) pointant vers LocalStack
│   ├── train.py          # Training job : entraîne et sauvegarde le modèle sur S3
│   ├── evaluate.py        # Evaluation job : mesure la qualité du modèle
│   └── predict.py         # Prediction : classe un texte via le modèle stocké sur S3
└── README.md             # Ce fichier
```

## Prérequis

- [Docker](https://docs.docker.com/get-docker/) et Docker Compose (plugin `docker compose`)
- AWS CLI v2 (voir installation ci-dessous)

Vérifier que tout est installé :
```bash
docker --version
docker compose version
aws --version
```

### Installation d'AWS CLI v2

Documentation officielle complète : [Installing or updating the AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)

**Linux (x86_64) :**
```bash
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install
```
Pour une machine ARM (ex. Raspberry Pi, certains Mac/serveurs ARM), remplacer l'URL par
`https://awscli.amazonaws.com/awscli-exe-linux-aarch64.zip`.

**Windows :**
- Télécharger l'installeur MSI officiel : [AWSCLIV2.msi](https://awscli.amazonaws.com/AWSCLIV2.msi)
- Double-cliquer sur le fichier téléchargé et suivre l'assistant d'installation.
- Ou en ligne de commande (PowerShell/CMD en administrateur) :
  ```powershell
  msiexec.exe /i https://awscli.amazonaws.com/AWSCLIV2.msi
  ```

**macOS :**
```bash
curl "https://awscli.amazonaws.com/AWSCLIV2.pkg" -o "AWSCLIV2.pkg"
sudo installer -pkg AWSCLIV2.pkg -target /
```

Dans tous les cas, vérifier l'installation avec :
```bash
aws --version
```

## Étapes pour lancer le projet

### 1. Démarrer LocalStack

Depuis le dossier du projet :
```bash
docker compose up -d
```

Vérifier que le conteneur tourne :
```bash
docker compose ps
```

Vérifier que le service S3 est disponible :
```bash
curl -s http://localhost:4566/_localstack/health
```
Le service `s3` doit apparaître comme `"available"`.

### 2. Exécuter le script de test

**Linux/macOS :**
```bash
./script.sh
```

**Windows (PowerShell) :**
```powershell
.\script.ps1
```
> Si l'exécution est bloquée par la politique de sécurité PowerShell (erreur
> "cannot be loaded because running scripts is disabled on this system"), autoriser
> les scripts locaux pour la session courante :
> ```powershell
> Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
> ```

Ce script :
- crée un bucket `mon-bucket`
- envoie `dataset.csv` dedans
- liste le contenu du bucket

Résultat attendu :
```
make_bucket: mon-bucket
upload: ./dataset.csv to s3://mon-bucket/dataset.csv
2026-07-10 06:23:57       2145 dataset.csv
```

### 3. Entraîner, évaluer et prédire le modèle de classification

Installer les dépendances Python (une seule fois). Sur Debian/Ubuntu récents, l'environnement
Python système est "externally managed" : passer par un environnement virtuel dédié au projet.

```bash
sudo apt install -y python3-venv   # si `python3 -m venv` échoue avec "ensurepip is not available"
python3 -m venv .venv
source .venv/bin/activate          # sous Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

Lancer tout le pipeline en une commande (bucket + upload + train + evaluate + predict) :

**Linux/macOS :**
```bash
./run_ml_pipeline.sh
```

**Windows (PowerShell) :**
```powershell
.\run_ml_pipeline.ps1
```

Ou exécuter chaque étape séparément depuis le dossier `ml/` (venv activé) :

**Linux/macOS :**
```bash
cd ml
python3 train.py      # entraîne le modèle (TF-IDF + régression logistique) et le sauvegarde sur S3
python3 evaluate.py   # évalue le modèle sur un jeu de test, affiche accuracy + rapport
python3 predict.py "Ce service est vraiment excellent"   # prédit le sentiment d'un texte
```

**Windows (PowerShell) :**
```powershell
cd ml
python train.py       # entraîne le modèle (TF-IDF + régression logistique) et le sauvegarde sur S3
python evaluate.py    # évalue le modèle sur un jeu de test, affiche accuracy + rapport
python predict.py "Ce service est vraiment excellent"   # prédit le sentiment d'un texte
```

Résultat réellement observé (dataset de 30 lignes, 21 exemples d'entraînement / 9 de test) :
```
Modèle entraîné sur 21 exemples -> s3://mon-bucket/model/sentiment_model.joblib

Accuracy: 0.56
              precision    recall  f1-score   support

         bad       0.33      0.33      0.33         3
        good       0.33      0.33      0.33         3
     neutral       1.00      1.00      1.00         3

    accuracy                           0.56         9
   macro avg       0.56      0.56      0.56         9
weighted avg       0.56      0.56      0.56         9

Texte : 'Ce service est vraiment excellent'
Sentiment prédit : good
```
L'accuracy modeste (0.56) s'explique par la petite taille du dataset (30 lignes au total) — normal pour
un exemple pédagogique. Avec un vrai training job SageMaker/Vertex AI, ce même pipeline s'appliquerait
à des jeux de données bien plus larges pour de meilleurs résultats.

Le modèle et ses artefacts ne vivent que dans le bucket S3 (`s3://mon-bucket/model/sentiment_model.joblib`) —
exactement comme un training job SageMaker/Vertex AI écrirait son modèle dans un bucket cloud.

**Vérifier le modèle entraîné via AWS CLI :**
```bash
aws --endpoint-url=http://localhost:4566 s3 ls s3://mon-bucket/model/
aws --endpoint-url=http://localhost:4566 s3 cp s3://mon-bucket/model/sentiment_model.joblib ./model_downloaded.joblib
```

### 4. Arrêter LocalStack

```bash
docker compose down
```

## Vérification et affichage du dataset.csv uploadé dans LocalStack

Une fois le bucket rempli (`docker compose up -d` puis `./script.sh`), plusieurs façons de vérifier/afficher le contenu :

**Lister (déjà fait par script.sh) :**
```bash
aws --endpoint-url=http://localhost:4566 s3 ls s3://mon-bucket/
```

**Afficher le contenu directement dans le terminal (sans le télécharger sur disque) :**
```bash
aws --endpoint-url=http://localhost:4566 s3 cp s3://mon-bucket/dataset.csv -
```
Le `-` en destination envoie le contenu vers stdout.

**Ou le télécharger puis le lire :**
```bash
aws --endpoint-url=http://localhost:4566 s3 cp s3://mon-bucket/dataset.csv ./downloaded.csv
cat downloaded.csv
```

**Depuis un navigateur / curl (l'API S3 de LocalStack répond en HTTP simple, sans auth par défaut) :**
```
http://localhost:4566/mon-bucket/dataset.csv
```
En tapant cette URL dans un navigateur, tu verras le contenu brut du fichier (comme un objet S3 public).

## Installation d'un visualisateur de ressources (Filestash)

LocalStack Community (l'édition gratuite utilisée ici) n'inclut pas de console web façon AWS/Azure/GCP pour naviguer visuellement dans les buckets. On ajoute donc [Filestash](https://www.filestash.app/), une interface web open-source qui sait se connecter à n'importe quel endpoint compatible S3 — y compris LocalStack — pour parcourir/télécharger les fichiers depuis un navigateur.

Le service est déjà déclaré dans [docker-compose.yml](docker-compose.yml) :
```yaml
  filestash:
    image: machines/filestash
    ports:
      - "8334:8334"
    volumes:
      - "filestash_data:/app/data/state/"
    depends_on:
      - localstack

volumes:
  filestash_data:
```

> Note : on utilise un **volume Docker nommé** (`filestash_data`) plutôt qu'un dossier bind-mounté (`./volume/...`), car Filestash a besoin que `/app/data/state` contienne déjà sa structure interne (config, logs, db...) au démarrage. Un volume nommé vide se fait automatiquement pré-remplir par Docker avec le contenu de l'image ; un bind-mount vers un dossier hôte vide écrase cette structure et fait planter le conteneur.

### Étapes de configuration

1. Démarrer le service (en même temps que LocalStack) :
   ```bash
   docker compose up -d
   ```
2. Ouvrir dans un navigateur : [http://localhost:8334/admin/storage](http://localhost:8334/admin/storage)
   (au premier accès, définir le mot de passe admin demandé — sécurité locale à Filestash, sans rapport avec AWS/LocalStack).

3. ⚠️ **Ne pas utiliser** le preset "S3 Storage - Use your AWS credentials" proposé sur `/admin/setup` : il pointe en dur vers le vrai AWS (`s3.amazonaws.com`) et n'offre aucun champ pour indiquer un endpoint personnalisé — les identifiants factices `test`/`test` de LocalStack y seront donc toujours rejetés (`invalid credentials`). La configuration doit se faire manuellement dans **Storage**.

4. Dans **Storage Backend**, sélectionner **S3** (le champ se remplit avec `s3`).

5. Dans **Authentication Middleware**, sélectionner **PASSTHROUGH** — ce mode connecte directement au backend sans écran de login (contrairement à HTPASSWD/LDAP/LOCAL/WORDPRESS qui demandent de gérer des comptes séparés).

6. Dans le champ **Strategy** du bloc Passthrough, remplacer `username_and_password` par **`direct`** : ce mode redirige immédiatement vers le storage en utilisant les valeurs saisies dans "Attribute Mapping", sans jamais afficher de formulaire.

7. Dans **Attribute Mapping**, remplacer les valeurs par défaut (`{{ .user }}` / `{{ .password }}`) par des valeurs **en dur** :

   | Champ | Valeur |
   |---|---|
   | 1er champ (access key) | `test` |
   | 2e champ (secret key) | `test` |
   | Region | `us-east-1` |
   | Endpoint | `http://localstack:4566` (nom du service Docker, résolu via le réseau interne de `docker compose` — pas `localhost`) |
   | Path | `mon-bucket/` *(optionnel — laisser vide pour voir tous les buckets)* |
   | Role ARN / Session Token / Encryption Key / Num. Thread / List Object Timeout | laisser vide |

8. Sauvegarder, puis aller sur [http://localhost:8334/files/](http://localhost:8334/files/) : le dossier `mon-bucket` apparaît directement, sans écran de connexion. En cliquant dedans, `dataset.csv` est visible et peut être ouvert/téléchargé depuis le navigateur.

## Points importants / pièges rencontrés

- **Image Docker** : le tag `latest` de `localstack/localstack` nécessite désormais un
  jeton de licence (LocalStack a évolué vers un modèle payant même pour certaines
  fonctionnalités de base). Ce projet utilise donc l'image épinglée
  `localstack/localstack:3.4`, qui reste 100% gratuite (édition Community).
- **Checksums AWS CLI** : les versions récentes d'AWS CLI v2 envoient par défaut des
  checksums en "trailer" HTTP que LocalStack 3.4 ne supporte pas encore. Le script
  désactive ce comportement via les variables :
  ```bash
  export AWS_REQUEST_CHECKSUM_CALCULATION=when_required
  export AWS_RESPONSE_CHECKSUM_VALIDATION=when_required
  ```
- **Filestash et le volume `/app/data/state`** : monter ce chemin sur un dossier hôte
  vide (bind-mount) écrase la structure interne que Filestash y installe au premier
  démarrage (config, logs, base sqlite...), ce qui fait planter le conteneur avec
  l'erreur `open /app/data/state/log/access.log: no such file or directory`. Solution :
  utiliser un volume Docker **nommé** (`filestash_data`), que Docker pré-remplit
  automatiquement avec le contenu de l'image au premier lancement.

## Aller plus loin

Pour activer d'autres services (DynamoDB, SQS, Lambda...), modifier la variable
`SERVICES` dans [docker-compose.yml](docker-compose.yml), par exemple :
```yaml
environment:
  - SERVICES=s3,sqs,dynamodb
```

Côté pipeline ML :
- Entraîner sur un dataset plus grand (des centaines/milliers de lignes) pour une accuracy plus représentative
- Essayer un autre algorithme dans [ml/train.py](ml/train.py) (`MultinomialNB`, `LinearSVC`...)
- Transposer ce même pipeline (dataset en S3 → training job → modèle en S3 → prédiction) vers un vrai
  Amazon SageMaker ou Vertex AI, une fois sur un compte cloud réel
