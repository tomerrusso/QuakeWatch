# QuakeWatch - DevOps Project

Flask application that displays earthquake data (USGS API), taken through a full DevOps pipeline: Docker, Kubernetes, Helm, GitHub Actions and ArgoCD.

## Repository structure 
## Phase 1 - Docker

Prerequisites: Docker, Docker Compose.

Build and run:

```bash
docker build -t quakewatch .
docker run -p 5002:5000 quakewatch
```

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

## Phase 3 - CI/CD (GitHub Actions)

- **CI** (`.github/workflows/ci.yaml`): runs on every push to a non-main branch. Installs and runs pylint on all Python files, then builds the Docker image.
- **CD** (`.github/workflows/cd.yaml`): runs on every merge to `main`. Builds the image and pushes it to Docker Hub.

Required repository secrets: `DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`.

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
kubectl port-forward svc/argocd-server -n argocd 8080:443
```

## Links

- GitHub: https://github.com/tomerrusso/QuakeWatch
- Docker Hub: https://hub.docker.com/r/tomerusso/quakewatch
