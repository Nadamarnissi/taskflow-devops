# TaskFlow

[![TaskFlow CI](https://github.com/Nadamarnissi/taskflow-devops/actions/workflows/ci.yml/badge.svg)](https://github.com/Nadamarnissi/taskflow-devops/actions/workflows/ci.yml)
[![Monitoring Validation](https://github.com/Nadamarnissi/taskflow-devops/actions/workflows/monitoring.yml/badge.svg)](https://github.com/Nadamarnissi/taskflow-devops/actions/workflows/monitoring.yml)
[![HPA Validation](https://github.com/Nadamarnissi/taskflow-devops/actions/workflows/hpa.yml/badge.svg)](https://github.com/Nadamarnissi/taskflow-devops/actions/workflows/hpa.yml)
[![Alertmanager Validation](https://github.com/Nadamarnissi/taskflow-devops/actions/workflows/alertmanager.yml/badge.svg)](https://github.com/Nadamarnissi/taskflow-devops/actions/workflows/alertmanager.yml)

## Présentation

TaskFlow est une application de gestion de tâches développée dans le cadre du projet individuel DevOps de l'EMSI.

L'objectif du projet est de mettre en place une chaîne DevSecOps complète, intégrant l'automatisation des tests, la conteneurisation, la sécurité, le déploiement continu, l'infrastructure déclarative et l'observabilité.

## Fonctionnalités

- Création, consultation, modification et suppression des tâches.
- Gestion des statuts et des priorités.
- Validation des données.
- Documentation interactive Swagger.
- Vérification de la disponibilité de l'API.
- Tests automatisés et couverture du code.

## Architecture DevSecOps

```mermaid
flowchart TB
    DEV[Développeur] --> GIT[GitHub - branche main]

    subgraph CI["Intégration continue - GitHub Actions"]
        BUILD[Compilation et tests Pytest]
        GITLEAKS[Gitleaks]
        SONAR[SonarQube]
        DOCKER[Docker Build]
        TRIVY[Trivy]
        PUBLISH[Publication de la version]

        BUILD --> DOCKER
        GITLEAKS --> DOCKER
        DOCKER --> TRIVY
        TRIVY --> PUBLISH
        SONAR --> PUBLISH
    end

    GIT --> BUILD
    GIT --> GITLEAKS
    GIT --> SONAR

    PUBLISH --> GHCR[GitHub Container Registry]
    PUBLISH --> DEPLOY[Branche deploy]
    DEPLOY --> ARGO[Argo CD - GitOps]

    subgraph INFRA["Infrastructure as Code"]
        TF[Terraform] --> ANSIBLE[Ansible]
    end

    TF --> K8S
    ANSIBLE --> K8S

    subgraph K8S["Kubernetes - Kind / Azure AKS"]
        TRAEFIK[Traefik / HTTPS]
        STAGING[Staging]
        PROD[Production cible]
        DEVENV[Development]

        subgraph APP["Composants applicatifs par environnement"]
            API[FastAPI - TaskFlow]
            DB[(PostgreSQL)]
            PVC[(Volume persistant)]
            HPA[Horizontal Pod Autoscaler]
            METRICS[Metrics Server]

            API --> DB
            DB --> PVC
            METRICS --> HPA
            HPA --> API
        end

        TRAEFIK --> STAGING
        TRAEFIK --> PROD
        STAGING --> APP
        PROD --> APP
        DEVENV --> APP
    end

    ARGO -->|Synchronisation automatique| STAGING
    ARGO -->|Synchronisation manuelle| PROD
    GHCR -->|Image versionnée| API

    subgraph OBS["Monitoring et observabilité"]
        PROM[Prometheus]
        GRAFANA[Grafana]
        ALLOY[Grafana Alloy]
        LOKI[Loki]
        ALERT[Alertmanager]

        PROM --> GRAFANA
        PROM --> ALERT
        ALLOY --> LOKI
        LOKI --> GRAFANA
    end

    K8S -->|Métriques Kubernetes| PROM
    K8S -->|Logs des pods| ALLOY
    ALERT --> EMAIL[Notifications Gmail]
```

L'architecture représente les composants implémentés et l'organisation cible du projet. Les validations ont été réalisées sur des clusters Kubernetes Kind locaux et temporaires dans GitHub Actions. Le déploiement Azure AKS a été validé.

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
| Ingress Controller | Traefik |
| Gestion des packages Kubernetes | Helm |
| Autoscaling | HPA, Metrics Server |
| Monitoring | Prometheus, Grafana, Alertmanager |
| Logs | Loki, Grafana Alloy |
| Notifications | SMTP, Gmail |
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

Le pipeline bloque les vulnérabilités critiques ainsi que les vulnérabilités de sévérité élevée disposant d'un correctif.

### Sécurité des conteneurs et de Kubernetes

- Exécution du conteneur applicatif avec un utilisateur non-root.
- Gestion des secrets avec Kubernetes Secrets.
- Isolation réseau avec Network Policies.
- Contrôle des accès avec RBAC.
- Communication HTTPS via Traefik.
- Séparation des environnements.
- Gestion des identifiants SMTP avec GitHub Secrets.

## Kubernetes

L'application dispose de manifests Kubernetes permettant la gestion des composants suivants :

- Deployments.
- Services.
- StatefulSets.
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

### Persistance des données

PostgreSQL est déployé sous forme de StatefulSet.

Les données sont stockées dans des volumes persistants Kubernetes, indépendamment du cycle de vie des pods.

### Haute disponibilité et santé des services

Les probes Kubernetes permettent de vérifier la disponibilité de l'application et de redémarrer les conteneurs lorsque nécessaire.

### Horizontal Pod Autoscaler

Le HPA adapte automatiquement le nombre de réplicas de l'API en fonction de l'utilisation CPU.

| Paramètre | Valeur |
|---|---|
| Réplicas minimum | 1 |
| Réplicas maximum | 3 |
| Seuil CPU | 60 % de la ressource demandée |
| Source des métriques | Metrics Server |

Le manifeste est défini dans :

`k8s/hpa.yaml`

### Validation de l'autoscaling

Le workflow `.github/workflows/hpa.yml` crée un cluster Kubernetes temporaire, déploie PostgreSQL et l'application, installe Metrics Server et génère une charge HTTP.

Résultats du workflow HPA Validation #1 :

| Indicateur | Résultat |
|---|---|
| Statut | Success |
| Durée | 2 min 46 s |
| Nombre initial de réplicas | 1 |
| Utilisation CPU mesurée | 501 % de la ressource demandée |
| Seuil CPU | 60 % |
| Nombre final de réplicas opérationnels | 3 |
| Événement Kubernetes | SuccessfulRescale |

L'augmentation automatique du nombre de réplicas a été validée.

Les rapports sont disponibles dans l'artifact `hpa-reports`.

[Consulter les validations HPA](https://github.com/Nadamarnissi/taskflow-devops/actions/workflows/hpa.yml)

## GitOps avec Argo CD

Argo CD assure la synchronisation des manifests Kubernetes versionnés dans Git.

Le pipeline CI/CD publie une nouvelle image Docker dans GHCR après validation des tests et des contrôles de sécurité.

La référence de l'image est ensuite mise à jour automatiquement dans la branche `deploy`.

### Stratégie de déploiement

- Synchronisation automatique de l'environnement staging.
- Synchronisation manuelle de l'environnement prod.
- Traçabilité des versions par SHA de commit.
- Correction automatique des dérives sur staging avec Self-Heal.
- Compatibilité avec le HPA grâce à la gestion des différences du nombre de réplicas.

Staging et prod sont Synced et Healthy.

### Rollback

Le versionnement des manifests et des images Docker permet de revenir à une version antérieure de l'application en cas de problème.

Rollback validé en dev en 1,868 seconde.

## Infrastructure as Code

### Terraform

Terraform permet de définir et de provisionner l'infrastructure de manière déclarative.

L'infrastructure expérimentée comprend :

- La création d'un cluster Kubernetes avec Kind.
- La gestion distante de l'état Terraform.
- Le stockage de l'état dans Kubernetes.
- Le verrouillage de l'état.

Les fichiers Terraform sont disponibles dans :

`infra/terraform/`

### Ansible

Ansible automatise la configuration de l'infrastructure.

Le playbook permet notamment :

- La création des namespaces.
- La configuration des Network Policies et RBAC.
- La génération et la gestion des secrets.
- Le déploiement de PostgreSQL.
- L'installation de Traefik.
- L'installation d'Argo CD.
- La configuration HTTPS.
- L'installation de Metrics Server.
- La configuration du HPA.

Le playbook est disponible dans :

`infra/ansible/bootstrap.yaml`

L'exécution complète d'Ansible a été validée sur un cluster Kind neuf via GitHub Actions.

La recréation de l'infrastructure Kind avec infra/bootstrap.sh, après préparation du backend Terraform, a été validée de bout en bout.

Azure AKS a été provisionné et validé manuellement.

## Monitoring et observabilité

La stack de supervision repose sur les composants suivants :

| Composant | Rôle |
|---|---|
| Prometheus | Collecte et interrogation des métriques |
| Grafana | Visualisation des métriques et des logs |
| Alertmanager | Gestion et envoi des alertes |
| Loki | Stockage et interrogation des logs |
| Grafana Alloy | Collecte des logs Kubernetes |
| Node Exporter | Métriques des nœuds |
| Kube State Metrics | Métriques des ressources Kubernetes |
| Helm | Installation des composants de supervision |

### Monitoring avec Prometheus

Prometheus permet de collecter les métriques du cluster Kubernetes, notamment les métriques CPU, mémoire et disponibilité des ressources.

### Visualisation avec Grafana

Grafana permet de centraliser la visualisation des métriques et des logs à partir des sources de données Prometheus et Loki.

La validation automatisée a confirmé la présence de 26 tableaux de bord, notamment :

- Kubernetes API Server.
- Kubernetes Compute Resources.
- Kubernetes Networking.
- Kubernetes Pods.
- Kubernetes Workloads.
- Kubernetes Persistent Volumes.
- Node Exporter.
- Prometheus Overview.
- Alertmanager Overview.

### Alertes personnalisées

Les règles d'alerte sont définies dans :

`k8s/monitoring/alerts.yaml`

| Alerte | Condition | Sévérité |
|---|---|---|
| TaskFlowAPIDown | Aucune réplique de l'API disponible | Critical |
| TaskFlowDatabaseDown | Aucune réplique PostgreSQL prête | Critical |
| TaskFlowContainerRestarting | Augmentation du compteur de redémarrages sur 5 minutes | Warning |

Les trois règles ont été testées automatiquement avec promtool à partir de métriques simulées.

## Notifications Alertmanager

Alertmanager permet de transmettre les alertes Prometheus par e-mail via Gmail SMTP.

### Gestion sécurisée des identifiants

Les identifiants SMTP sont stockés dans GitHub Secrets :

- `SMTP_USERNAME`
- `SMTP_PASSWORD`
- `SMTP_TO`

Aucun mot de passe SMTP n'est enregistré dans le code source.

La connexion SMTP utilise le port 587 avec STARTTLS.

### Validation des notifications

Le workflow `.github/workflows/alertmanager.yml` installe la stack de monitoring et génère des métriques simulant les trois incidents.

Résultats du workflow Alertmanager Validation #1 :

| Vérification | Résultat |
|---|---|
| Statut du workflow | Success |
| Durée | 3 min 54 s |
| TaskFlowAPIDown | Active |
| TaskFlowDatabaseDown | Active |
| TaskFlowContainerRestarting | Active |
| Notifications e-mail envoyées | 3 |
| Échecs d'envoi | 0 |

Les trois alertes ont été reçues par Alertmanager et les trois notifications SMTP ont été envoyées avec succès.

Les rapports sont disponibles dans l'artifact `alertmanager-reports`.

[Consulter les validations Alertmanager](https://github.com/Nadamarnissi/taskflow-devops/actions/workflows/alertmanager.yml)

## Centralisation des logs

Grafana Alloy collecte les logs des pods Kubernetes et les transmet à Loki.

Loki permet de stocker et d'interroger les logs collectés.

La source de données Loki est configurée dans Grafana avec l'identifiant `taskflow-loki`.

### Validation de la collecte

Un pod de test génère régulièrement le message :

```text
taskflow-loki-validation
```

La requête LogQL utilisée pour rechercher ce message est :

```logql
{namespace="dev"} |= "taskflow-loki-validation"
```

La collecte du log a été validée directement via Loki, puis via l'API Grafana.

Trois entrées de logs ont été récupérées depuis Grafana lors du scénario de validation.

## Validation automatisée du monitoring

Le workflow `.github/workflows/monitoring.yml` automatise :

1. La création d'un cluster Kubernetes temporaire avec Kind.
2. L'installation de Prometheus, Grafana et Alertmanager avec Helm.
3. La vérification de la disponibilité des composants.
4. Les tests unitaires des règles d'alerte avec promtool.
5. L'installation de Loki et Grafana Alloy.
6. La génération d'un log de test.
7. La vérification de la collecte des logs.
8. La vérification de l'intégration Loki dans Grafana via son API.
9. La récupération de la liste des tableaux de bord Grafana.
10. La génération des rapports de validation.

### Résultats du workflow Monitoring Validation #9

| Vérification | Résultat |
|---|---|
| Statut du workflow | Success |
| Durée totale | 3 min 54 s |
| Prometheus | Running |
| Grafana | Running |
| Alertmanager | Running |
| Loki | Running |
| Grafana Alloy | Running |
| Tests des trois règles d'alerte | Réussis |
| Collecte du log de test | Validée |
| Interrogation de Loki | Validée |
| Intégration Loki dans Grafana | Validée via API |
| Tableaux de bord Grafana | 26 |
| Entrées de logs récupérées via Grafana | 3 |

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
| grafana-loki-query.json | Résultat de la requête Loki via Grafana |
| grafana-dashboards.json | Liste des tableaux de bord Grafana |

[Consulter les validations Monitoring](https://github.com/Nadamarnissi/taskflow-devops/actions/workflows/monitoring.yml)

## Synthèse des validations

| Domaine | Résultat |
|---|---|
| Tests unitaires | 10 tests réussis |
| Couverture initiale | 98 % |
| CI/CD | Validé |
| Docker | Validé |
| Gitleaks | Intégré |
| SonarQube | Intégré |
| Trivy | Intégré |
| GHCR | Validé |
| Kubernetes | Validé sur Kind et AKS |
| Argo CD | Staging synchronisé |
| Terraform | Provisionnement Kind validé |
| Ansible | Configuration complète validée en CI |
| Autoscaling HPA | Passage de 1 à 3 réplicas validé |
| Prometheus | Validé |
| Grafana | Intégration validée via API |
| Loki | Collecte de logs de test validée |
| Grafana Alloy | Validé |
| Alertmanager | 3 alertes actives |
| Notifications SMTP | 3 envois réussis, 0 échec |

### Workflows de validation

| Workflow | Durée | Statut |
|---|---|---|
| HPA Validation #1 | 2 min 46 s | Success |
| Alertmanager Validation #1 | 3 min 54 s | Success |
| Monitoring Validation #9 | 3 min 54 s | Success |

## Structure du projet

```text
taskflow-devops/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       ├── monitoring.yml
│       ├── hpa.yml
│       └── alertmanager.yml
├── app/
├── tests/
├── gitops/
│   └── argocd.yaml
├── infra/
│   ├── ansible/
│   │   └── bootstrap.yaml
│   ├── terraform/
│   └── bootstrap.sh
├── k8s/
│   ├── monitoring/
│   │   ├── alerts.yaml
│   │   ├── alert-tests.yaml
│   │   ├── values.yaml
│   │   ├── loki-values.yaml
│   │   └── alloy-values.yaml
│   ├── api.yaml
│   ├── postgres.yaml
│   ├── hpa.yaml
│   ├── ingress-staging.yaml
│   ├── ingress-prod.yaml
│   ├── namespaces.yaml
│   ├── network-policy.yaml
│   ├── rbac.yaml
│   └── kustomization.yaml
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Reproduire les validations

Depuis l'onglet Actions du dépôt GitHub, les workflows suivants peuvent être exécutés manuellement :

- HPA Validation.
- Alertmanager Validation.
- Monitoring Validation.

Chaque workflow crée son propre environnement Kubernetes temporaire et génère des artifacts contenant les preuves de validation.

Le workflow Alertmanager nécessite la configuration préalable des trois GitHub Secrets SMTP.

Docker Desktop n'est pas nécessaire pour exécuter ces validations sur GitHub Actions.

## Limites et perspectives

Les éléments suivants restent à réaliser ou à approfondir :

- Automatisation du provisionnement Azure AKS.
- Validation continue des objectifs de disponibilité, de latence et de taux d'erreurs applicatifs.
- Intégration éventuelle d'un frontend React.

Les tests des alertes utilisent des métriques simulées sur des clusters temporaires. Ils ne correspondent pas à des incidents réels de production.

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
- [x] GitOps avec Argo CD pour staging
- [x] Provisionnement Terraform sur Kind
- [x] Configuration complète Ansible
- [x] Recréation automatisée de l'infrastructure Kind en CI
- [x] Configuration et validation de Metrics Server en CI
- [x] Validation de la montée en charge automatique du HPA
- [x] Monitoring avec Prometheus
- [x] Configuration Grafana
- [x] Configuration Alertmanager
- [x] Tests unitaires des règles d'alerte
- [x] Validation des trois alertes de bout en bout avec métriques simulées
- [x] Validation de l'envoi des notifications e-mail
- [x] Centralisation des logs de test avec Loki et Alloy
- [x] Validation de l'intégration Loki dans Grafana via API
- [x] Inventaire des tableaux de bord Grafana
- [x] Automatisation des validations techniques
- [x] Schéma d'architecture
- [x] Documentation technique README
- [x] Déploiement Azure AKS
- [x] Validation fonctionnelle des trois environnements
- [ ] Rapport final

## Conclusion

TaskFlow démontre la mise en œuvre d'une chaîne DevSecOps intégrant l'automatisation des tests, la sécurité, la conteneurisation, le déploiement GitOps, l'infrastructure déclarative et l'observabilité.

Les workflows automatisés ont permis de valider la montée en charge horizontale de l'API, la collecte et l'interrogation des logs ainsi que la génération et l'envoi de notifications d'alerte.

Le projet est déployé et testé sur Azure AKS.

## Cadre académique

- Établissement : EMSI
- Module : DevOps
- Formateur : Said WAHID
- Année universitaire : 2026-2027
- Type : Projet individuel

## Résultats Azure AKS - 29 décembre 2026

- Cluster : taskflow-aks, Belgium Central.
- Environnements : dev, staging, prod opérationnels.
- HPA : passage de 1 à 3 réplicas en staging.
- Rollback dev : 1,868 seconde.
- Latence Traefik : staging 3,48 ms, prod 2,96 ms.
- Taux d'erreurs HTTP : 0 % pendant le test.
- Logs Loki : trois environnements validés.
- PodMonitor : k8s/monitoring/traefik-podmonitor.yaml.
- Limites : AKS manuel, mononœud, SMTP validé en CI uniquement.


## Validation Infrastructure as Code

- Workflow : IaC Validation #1.
- Statut : Success.
- Durée : 3 min 49 s.
- Terraform : aucune dérive détectée.
- Ansible : configuration complète réussie.
- API : HTTP 200 dans dev, staging et prod.
- Argo CD : Synced et Healthy.
- Artifact : iac-reports.
- Runner distant GitHub Actions, sans Docker local.
- Provisionnement Azure AKS : manuel.
