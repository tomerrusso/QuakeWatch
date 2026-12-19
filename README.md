# QuakeWatch - DevOps Project

Flask application that displays earthquake data (USGS API), taken through a full DevOps pipeline: Docker, Kubernetes, Helm, GitHub Actions and ArgoCD.

## Repository structure
```
.
├── app.py, dashboard.py, utils.py   # Flask application
├── Dockerfile, docker-compose.yml   # Phase 1 - Docker
├── k8s/                             # Phase 2 - Kubernetes manifests
├── quakewatch-chart/                # Phase 3 - Helm chart
├── argocd/application.yaml          # Phase 3 - ArgoCD application
└── .github/workflows/               # GitHub Actions: ci.yaml, cd.yaml
```
 

## Phase 1 - Docker

Prerequisites: Docker, Docker Compose.

Build and run:

```bash
docker build -t quakewatch .
docker run -p 5002:5000 quakewatch
```

(Host port 5002 maps to port 5000 inside the container.)

Run with Docker Compose:

```bash
docker compose up --build
docker compose down
```

Open: http://localhost:5002

Image on Docker Hub:

```bash
docker pull tomerusso/quakewatch:1.0
```

## Phase 2 - Kubernetes

Prerequisites: a Kubernetes cluster (Docker Desktop) and kubectl.

```bash
kubectl apply -f k8s/
kubectl get deployments,rs,pods,svc,hpa,cronjob
kubectl port-forward svc/quakewatch-service 5002:5000
```

Included resources:

- Deployment (3 replicas, managed by a ReplicaSet) with liveness and readiness probes
- Service (NodePort)
- ConfigMap and Secret (demo values only)
- HorizontalPodAutoscaler (2-6 pods, 50% CPU)
- CronJob that checks every minute that the service is up from inside the cluster

## Phase 3 - Helm

The chart in `quakewatch-chart/` packages all of the above resources.

```bash
helm lint quakewatch-chart
helm install quakewatch quakewatch-chart
```

Pull the published chart from Docker Hub (OCI):

```bash
helm pull oci://registry-1.docker.io/tomerusso/quakewatch --version 0.1.0
```

Values such as image tag, replicas, ports, HPA and CronJob are configurable in `values.yaml`.

## Phase 3 - GitOps (ArgoCD)

Install ArgoCD and create the application:

```bash
kubectl create namespace argocd
kubectl apply -n argocd --server-side -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl apply -f argocd/application.yaml
```

ArgoCD tracks the `quakewatch-chart` folder on the `main` branch with automated sync, prune and self-heal. Any change merged to `main` (for example the probes path change) is applied to the cluster automatically.

UI access:

```bash
kubectl port-forward svc/argocd-server -n argocd 8081:443
```

## Branching strategy

The repository uses a simple feature-branch workflow:

| Branch | Purpose |
|---|---|
| `main` | Stable, deployable code. No direct pushes, changes arrive only through Pull Requests |
| `feature/<name>` | One branch per change (e.g. `feature/ci`, `feature/change-probes`, `feature/final-docs`) |

Flow of a change:

1. Create a branch from an up-to-date `main`: `git checkout -b feature/<name>`
2. Commit and push the branch. **CI runs automatically** (pylint and Docker build)
3. Open a Pull Request to `main` once CI is green
4. Merge the Pull Request. **CD runs automatically** (build and push the image to Docker Hub)
5. If the change touched `quakewatch-chart/`, **ArgoCD syncs it to the cluster automatically**

## Workflows

| Workflow | File | Trigger | What it does |
|---|---|---|---|
| CI | `.github/workflows/ci.yaml` | push to any branch except `main` | Installs pylint, lints all Python files, builds the Docker image |
| CD | `.github/workflows/cd.yaml` | push to `main` (i.e. a merged PR) | Builds the image and pushes it to Docker Hub with the tags `latest` and the commit SHA |

Required repository secrets: `DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`.

## Links

- GitHub: https://github.com/tomerrusso/QuakeWatch
- Docker Hub: https://hub.docker.com/r/tomerusso/quakewatch

