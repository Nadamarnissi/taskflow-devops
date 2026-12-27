# TaskFlow

## Présentation

TaskFlow est une application de gestion de tâches développée dans
le cadre du projet individuel DevOps de l'EMSI.

L'objectif du projet est de mettre en place une chaîne DevSecOps
complète, de l'intégration continue au déploiement cloud,
en passant par la sécurité et la supervision.

## Fonctionnalités

- Création, consultation, modification et suppression des tâches.
- Gestion des statuts et des priorités.
- Validation des données.
- Documentation interactive Swagger.
- Vérification de la disponibilité de l'API.
- Tests automatisés et couverture du code.

## Stack technique

| Domaine | Technologie |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| ORM | SQLAlchemy |
| Base de données locale | SQLite |
| Base de données cible | PostgreSQL |
| Tests | Pytest |
| Versionnement | Git, GitHub |
| Conteneurisation | Docker |
| CI/CD | GitHub Actions |
| Infrastructure as Code | Terraform, Ansible |
| Orchestration | Kubernetes |
| Monitoring | Prometheus, Grafana |
| Logs | Loki |
| Sécurité | SonarQube, Trivy, Gitleaks |

Les composants DevOps seront intégrés progressivement.

## Installation du backend

### Créer un environnement virtuel

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Installer les dépendances

```bash
pip install -r requirements.txt
```

### Initialiser la base de données

```bash
python -c "from app.database import engine, Base; import app.models; Base.metadata.create_all(bind=engine)"
```

### Démarrer le serveur

```bash
python -m uvicorn app.main:app --reload
```

## Endpoints REST

| Méthode | Endpoint | Description |
|---|---|---|
| GET | / | Accueil de l'API |
| GET | /health | État de santé de l'application |
| GET | /tasks/ | Liste des tâches |
| POST | /tasks/ | Création d'une tâche |
| GET | /tasks/{task_id} | Consultation d'une tâche |
| PUT | /tasks/{task_id} | Modification d'une tâche |
| DELETE | /tasks/{task_id} | Suppression d'une tâche |

## Documentation API

- Swagger UI : http://localhost:8000/docs
- ReDoc : http://localhost:8000/redoc
- Health check : http://localhost:8000/health

## Tests automatisés

```bash
python -m pytest -v --cov=app --cov-report=term-missing --cov-report=xml
```

Résultats initiaux :

- 10 tests réussis.
- 98 % de couverture du code.

## Avancement du projet

- [x] Initialisation du projet
- [x] Développement de l'API REST
- [x] Base de données locale
- [x] Tests automatisés
- [ ] Intégration du frontend
- [ ] Conteneurisation Docker
- [ ] Pipeline CI/CD
- [ ] Analyse de sécurité
- [ ] Infrastructure as Code
- [ ] Déploiement cloud
- [ ] Orchestration Kubernetes
- [ ] Monitoring et alertes
- [ ] Centralisation des logs
- [ ] Documentation finale

## Cadre académique

- Établissement : EMSI
- Module : DevOps
- Formateur : Said WAHID
- Année universitaire : 2026-2027
- Type : Projet individuel
## Démarrage avec Docker Compose

Générer les variables d'environnement :

```bash
printf 'POSTGRES_PASSWORD=%s\n' "$(openssl rand -hex 24)" > .env
```

Construire et démarrer les services :

```bash
docker compose up -d --build
```

Vérifier les services :

```bash
docker compose ps
```

Arrêter les services sans supprimer les données :

```bash
docker compose down
```

Les données PostgreSQL sont conservées dans le volume
persistant `postgres-data`.