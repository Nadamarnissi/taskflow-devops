# TaskFlow

[![TaskFlow CI](https://github.com/Nadamarnissi/taskflow-devops/actions/workflows/ci.yml/badge.svg)](https://github.com/Nadamarnissi/taskflow-devops/actions/workflows/ci.yml)
[![Monitoring Validation](https://github.com/Nadamarnissi/taskflow-devops/actions/workflows/monitoring.yml/badge.svg)](https://github.com/Nadamarnissi/taskflow-devops/actions/workflows/monitoring.yml)

## Présentation

TaskFlow est une application de gestion de tâches développée dans le cadre du projet individuel DevOps de l'EMSI.

L'objectif du projet est de mettre en place une chaîne DevSecOps complète, de l'intégration continue au déploiement, en passant par la sécurité, l'infrastructure déclarative et la supervision.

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
| Backend | Python, FastAPI |
| ORM | SQLAlchemy |
| Base de données locale | SQLite |
| Base de données cible | PostgreSQL |
| Tests | Pytest |
| Versionnement | Git, GitHub |
| Conteneurisation | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| Registre de conteneurs | GitHub Container Registry (GHCR) |
| Infrastructure as Code | Terraform, Ansible |
| Orchestration | Kubernetes, Kind |
| GitOps | Argo CD, Kustomize |
| Gestion des packages Kubernetes | Helm |
| Monitoring | Prometheus, Grafana, Alertmanager |
| Logs | Loki, Grafana Alloy |
| Sécurité | SonarQube, Trivy, Gitleaks |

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
- Seuil minimal de couverture imposé par la CI : 85 %.

## Démarrage avec Docker Compose

### Génération des variables d'environnement

```bash
if [ ! -f .env ]; then
  printf 'POSTGRES_PASSWORD=%s\n' "$(openssl rand -hex 24)" > .env
  chmod 600 .env
fi
```

Le fichier `.env` ne doit pas être versionné.

### Construction et démarrage des services

```bash
docker compose up -d --build
```

### Vérification des services

```bash
docker compose ps
curl --fail http://localhost:8000/health
```

### Arrêt des services

```bash
docker compose down
```

Les données PostgreSQL sont conservées dans le volume persistant `postgres-data`.

## Pipeline CI/CD

Le pipeline GitHub Actions est défini dans `.github/workflows/ci.yml`.

Il automatise :

- La compilation du code source Python.
- L'exécution des tests automatisés.
- La vérification de la couverture du code.
- L'analyse de sécurité du dépôt.
- L'analyse de qualité du code.
- La construction de l'image Docker.
- Les smoke tests du conteneur.
- La vérification de l'exécution avec un utilisateur non-root.
- L'analyse des vulnérabilités de l'image Docker.
- La publication des images dans GHCR lors d'un push sur main.
- La mise à jour des manifests Kubernetes sur la branche deploy.

Les images Docker sont identifiées par le SHA du commit, permettant la traçabilité des versions.

### Artifacts

Les rapports générés par la CI sont disponibles dans GitHub Actions :

- `test-reports` : résultats des tests et couverture du code.
- `trivy-report` : rapport des vulnérabilités.
- `taskflow-image` : image Docker testée avant publication.

## Sécurité et DevSecOps

La sécurité est intégrée directement dans la chaîne CI/CD.

### Gitleaks

Détection des secrets et des informations sensibles dans l'historique Git.

### SonarQube

Analyse statique du code source, mesure de la qualité et vérification du Quality Gate.

### Trivy

Analyse des vulnérabilités présentes dans les images Docker.

Le pipeline bloque notamment les vulnérabilités critiques et les vulnérabilités de sévérité élevée disposant d'un correctif.

### Sécurité des conteneurs et de Kubernetes

- Exécution du conteneur applicatif avec un utilisateur non-root.
- Gestion des secrets avec Kubernetes Secrets.
- Isolation réseau avec Network Policies.
- Contrôle des accès avec RBAC.
- Communication HTTPS.
- Séparation des environnements.

## Kubernetes

L'application dispose de manifests Kubernetes permettant la gestion des composants suivants :

- Deployments.
- Services.
- StatefulSets.
- ConfigMaps.
- Secrets.
- PersistentVolumeClaims.
- Ingress.
- Horizontal Pod Autoscaler.
- Network Policies.
- RBAC.
- Liveness et Readiness Probes.

### Environnements

Trois environnements sont définis :

| Environnement | Utilisation |
|---|---|
| dev | Développement |
| staging | Validation avant production |
| prod | Environnement cible de production |

Les environnements sont gérés avec Kubernetes et Kustomize.

L'infrastructure Kubernetes a été expérimentée avec Kind. La validation complète de tous les environnements et de l'autoscaling sous charge reste à terminer.

## GitOps avec Argo CD

Argo CD assure la synchronisation des manifests Kubernetes versionnés dans Git.

Le pipeline CI/CD publie une nouvelle image Docker dans GHCR après validation des tests et des contrôles de sécurité.

La référence de l'image est ensuite mise à jour automatiquement dans la branche `deploy`.

Argo CD permet de synchroniser les ressources Kubernetes avec l'état déclaré dans Git. La synchronisation de l'environnement staging a été validée.

### Rollback

Le versionnement des manifests et des images Docker permet de revenir à une version antérieure de l'application en cas de problème.

## Infrastructure as Code

### Terraform

Terraform permet de définir et de provisionner l'infrastructure de manière déclarative.

L'infrastructure expérimentée comprend :

- La création d'un cluster Kubernetes avec Kind.
- La gestion distante de l'état Terraform.
- Le stockage de l'état dans Kubernetes.
- Le verrouillage de l'état.

### Ansible

Ansible automatise la configuration de l'infrastructure.

Les playbooks permettent de préparer les composants nécessaires à l'environnement Kubernetes.

Le playbook a été exécuté jusqu'à la phase Metrics Server. La validation complète de Metrics Server et du HPA reste à terminer.

Aucun déploiement sur un fournisseur cloud public n'a encore été validé.

## Monitoring et observabilité

La stack de supervision repose sur les composants suivants :

| Composant | Rôle |
|---|---|
| Prometheus | Collecte et interrogation des métriques |
| Grafana | Visualisation des métriques et des logs |
| Alertmanager | Gestion des alertes |
| Loki | Stockage et interrogation des logs |
| Grafana Alloy | Collecte des logs Kubernetes |
| Helm | Installation des composants de supervision |

### Monitoring avec Prometheus

Prometheus permet de collecter les métriques du cluster Kubernetes grâce notamment à kube-state-metrics et Node Exporter.

### Visualisation avec Grafana

Grafana permet de centraliser la visualisation des métriques et des logs à partir des sources de données Prometheus et Loki.

### Alertes personnalisées

Les règles d'alerte sont définies dans :

`k8s/monitoring/alerts.yaml`

| Alerte | Condition | Sévérité |
|---|---|---|
| TaskFlowAPIDown | Aucune réplique de l'API disponible | Critical |
| TaskFlowDatabaseDown | Aucune réplique PostgreSQL prête | Critical |
| TaskFlowContainerRestarting | Augmentation du compteur de redémarrages sur 5 minutes | Warning |

Les trois règles ont été testées automatiquement avec promtool à partir de métriques simulées.

### Centralisation des logs

Grafana Alloy collecte les logs des pods Kubernetes et les transmet à Loki.

Loki permet de stocker et d'interroger les logs collectés. La source de données Loki est également configurée dans Grafana.

La validation automatisée repose sur un pod de test générant le message suivant :

```text
taskflow-loki-validation
```

La requête suivante permet de rechercher ce message dans Loki :

```logql
{namespace="dev"} |= "taskflow-loki-validation"
```

La collecte et l'interrogation de ce log de test ont été validées avec succès.

## Validation automatisée du monitoring

Le workflow `.github/workflows/monitoring.yml` automatise :

1. La création d'un cluster Kubernetes temporaire avec Kind.
2. L'installation de Prometheus, Grafana et Alertmanager avec Helm.
3. La vérification de la disponibilité des composants.
4. Les tests unitaires des règles d'alerte avec promtool.
5. L'installation de Loki et Grafana Alloy.
6. La génération d'un log de test.
7. La vérification de la collecte des logs.
8. La génération des rapports de validation.

### Résultats du workflow Monitoring Validation #6

| Vérification | Résultat |
|---|---|
| Statut du workflow | Success |
| Durée totale | 3 min 24 s |
| Prometheus | Running |
| Grafana | Running |
| Alertmanager | Running |
| Loki | Running |
| Grafana Alloy | Running |
| TaskFlowAPIDown | Test réussi |
| TaskFlowDatabaseDown | Test réussi |
| TaskFlowContainerRestarting | Test réussi |
| Collecte du log de test | Validée |
| Interrogation de Loki | Validée |

Tous les pods du cluster de validation étaient opérationnels et sans redémarrage au moment de la collecte des diagnostics.

### Rapports de validation

L'artifact `monitoring-reports` contient :

| Fichier | Description |
|---|---|
| alert-tests.yaml | Scénarios de test des alertes |
| alert-tests.log | Résultats des tests |
| rules.json | Règles Prometheus |
| pods.txt | État des pods Kubernetes |
| events.txt | Événements Kubernetes |
| helm.txt | Liste des installations Helm |
| loki-query.json | Résultat de la requête Loki |
| loki-port-forward.log | Journal de connexion à Loki |

[Consulter le workflow Monitoring Validation #6](https://github.com/Nadamarnissi/taskflow-devops/actions/runs/52396821984)

## Limites et perspectives

Les éléments suivants restent à réaliser ou à valider :

- Intégration d'un frontend React.
- Déploiement sur un fournisseur cloud public.
- Validation complète du HPA sous charge.
- Réception effective des alertes par Alertmanager.
- Consultation des logs directement dans Grafana.
- Validation de la collecte des logs issus du trafic réel de TaskFlow.

## Avancement du projet

- [x] Initialisation du projet
- [x] Développement de l'API REST
- [x] Base de données SQLite et PostgreSQL
- [x] Tests automatisés
- [x] Conteneurisation Docker
- [x] Docker Compose
- [x] Pipeline CI/CD
- [x] Détection des secrets avec Gitleaks
- [x] Analyse de qualité avec SonarQube
- [x] Analyse des vulnérabilités avec Trivy
- [x] Publication des images dans GHCR
- [x] Orchestration Kubernetes
- [x] Configuration des environnements
- [x] Configuration HTTPS
- [x] Network Policies et RBAC
- [x] GitOps avec Argo CD
- [x] Provisionnement Terraform
- [x] Configuration initiale Ansible
- [x] Monitoring avec Prometheus et Grafana
- [x] Configuration Alertmanager
- [x] Tests unitaires des règles d'alerte
- [x] Centralisation des logs de test avec Loki et Alloy
- [x] Automatisation de la validation du monitoring
- [x] Documentation technique README
- [ ] Validation complète du HPA
- [ ] Validation de bout en bout des alertes
- [ ] Consultation des logs dans Grafana
- [ ] Intégration du frontend
- [ ] Déploiement cloud public
- [ ] Rapport final

## Cadre académique

- Établissement : EMSI
- Module : DevOps
- Formateur : Said WAHID
- Année universitaire : 2026-2027
- Type : Projet individuel