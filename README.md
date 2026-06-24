**Video link:** [https://nagarro-my.sharepoint.com/:v:/p/ankush02/IQCQbiWSqFn_RbIpsh0UPA4EAR2UMIsciEWOZifCMC8TsHI?e=np7rW5](https://nagarro-my.sharepoint.com/:v:/p/ankush02/IQCQbiWSqFn_RbIpsh0UPA4EAR2UMIsciEWOZifCMC8TsHI?e=np7rW5)

**Docker Link:** [https://hub.docker.com/repositories/ankushagarwal1994](https://hub.docker.com/repositories/ankushagarwal1994)

**Git link:** [https://github.com/ankush02nagarro/nagpKubeCtl/tree/main](https://github.com/ankush02nagarro/nagpKubeCtl/tree/main)

---

# Kubernetes Home Assignment — Multi-Tier Application on GKE

A two-tier product records application deployed on **Google Kubernetes Engine (GKE)**. The API tier is a Flask microservice; the database tier is PostgreSQL with persistent storage and seed data.

---

## Project Structure

```
.
├── services/
│   └── records-api/              # Flask API microservice
│       ├── api/
│       │   ├── config.py         # Environment configuration
│       │   ├── database.py       # PostgreSQL connection pool
│       │   └── routes/
│       │       ├── health.py     # /healthz probe endpoint
│       │       └── records.py    # /api/records endpoint
│       ├── run.py                # Gunicorn entry point
│       ├── Dockerfile
│       └── requirements.txt
├── database/
│   └── seed/
│       └── init.sql              # Schema and seed data (8 products)
├── manifests/
│   ├── api/                      # API tier Kubernetes resources
│   │   ├── configmap.yaml
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   ├── hpa.yaml
│   │   └── ingress.yaml
│   └── database/                 # Database tier Kubernetes resources
│       ├── secret.yaml
│       ├── configmap.yaml
│       ├── pvc.yaml
│       ├── service.yaml
│       └── deployment.yaml
└── README.md
```

---

## Architecture

```mermaid
graph TD
    Client([External Client]) -->|HTTP| Ingress[Ingress]
    Ingress --> AppService[app-service :80]
    AppService --> Pod1[records-api Pod]
    AppService --> Pod2[records-api Pod]
    AppService --> Pod3[records-api Pod]
    AppService --> Pod4[records-api Pod]

    Pod1 & Pod2 & Pod3 & Pod4 -->|ConfigMap + Secret| Config[app-config / db-secret]
    Pod1 & Pod2 & Pod3 & Pod4 -->|SQL| DBService[db-service :5432]
    DBService --> DBPod[PostgreSQL Pod]
    DBPod --> PVC[(PersistentVolumeClaim)]
    DBPod --> Seed[db-init-configmap]
```




| Tier     | Technology                   | Exposure                |
| -------- | ---------------------------- | ----------------------- |
| API      | Python 3.11, Flask, Gunicorn | External via Ingress    |
| Database | PostgreSQL 15                | Internal ClusterIP only |


---

## Requirements Covered

### API Tier (`services/records-api`)

- Exposes `GET /api/records` to fetch product records from PostgreSQL
- Runs **4 replicas** with rolling updates (`maxSurge: 1`, `maxUnavailable: 0`)
- **Liveness** and **readiness** probes on `/healthz`
- **HPA** scales between 4–10 pods at 70% CPU utilization
- Configuration via **ConfigMap**; credentials via **Secret**
- Connection pooling with `psycopg2.pool.SimpleConnectionPool`

### Database Tier (`manifests/database`)

- PostgreSQL with **8 pre-seeded** product records
- Data persisted through a **PersistentVolumeClaim**
- Not reachable outside the cluster (ClusterIP service)
- Pod restarts recover data from the mounted volume

### FinOps

- CPU and memory **requests/limits** defined for both tiers
- Three cost optimization strategies documented below

---

## Resource Allocation


| Component   | CPU Request | CPU Limit | Memory Request | Memory Limit |
| ----------- | ----------- | --------- | -------------- | ------------ |
| records-api | 100m        | 250m      | 128Mi          | 256Mi        |
| PostgreSQL  | 250m        | 500m      | 256Mi          | 512Mi        |


**Rationale:** The API tier is lightweight (Flask + Gunicorn). Requests keep scheduling predictable; limits prevent runaway usage during traffic spikes. PostgreSQL receives higher allocations to handle query caching and index lookups.

---

## Cost Optimization Opportunities

1. **GKE Autopilot or right-sized node pools** — Provision nodes based on actual pod requests instead of over-provisioning static VMs, reducing idle capacity waste.
2. **Spot VMs for the stateless API tier** — With 4+ replicas and HPA, Spot instances can cut compute cost significantly. Kubernetes reschedules pods if a node is reclaimed.
3. **HPA scale-down tuning** — Scale in during low-traffic periods so the cluster does not run maximum replicas around the clock.

---

## Prerequisites

- Google Cloud project with billing enabled
- `gcloud` CLI authenticated
- `kubectl` installed
- Docker installed locally
- A Docker Hub account (or other container registry)

---

## Deployment

### 1. Build and push the API image

```bash
   cd services/records-api

docker build -t ankushagarwal1994/records-api:v1.0.0 .
docker push ankushagarwal1994/records-api:v1.0.0
```

Update the image reference in `manifests/api/deployment.yaml` before applying.

### 2. Connect to your GKE cluster

```bash
gcloud container clusters get-credentials <cluster-name> \
  --region <region> \
  --project <project-id>
```

### 3. Deploy the database tier first

```bash
kubectl apply -f manifests/database/
```

Wait until the database pod is ready:

```bash
kubectl get pods -l app=db-pod
```

### 4. Deploy the API tier

```bash
kubectl apply -f manifests/api/
```

### 5. Verify the deployment

```bash
# All resources
kubectl get all

# HPA status
kubectl get hpa app-hpa

# Ingress external IP (may take a few minutes on GKE)
kubectl get ingress app-ingress
```

### 6. Test the API

```bash
curl http://<INGRESS_EXTERNAL_IP>/api/records
```

Expected response shape:

```json
{
  "status": "success",
  "pod_name": "app-deployment-xxxxx-yyyyy",
  "data": [
    {
      "id": 1,
      "name": "Kubernetes in Action",
      "description": "...",
      "price": 49.99,
      "stock": 100,
      "created_at": "..."
    }
  ]
}
```

---

## Verification Scenarios

### Database persistence after pod deletion

```bash
kubectl delete pod -l app=db-pod
kubectl get pods -l app=db-pod
curl http://8.233.214.95/api/records
```

### Health probe

```bash
kubectl port-forward svc/app-service 8080:80
curl http://localhost:8080/healthz
```

### Rolling update

```bash
kubectl set image deployment/app-deployment \
  records-api=<your-dockerhub-username>/records-api:v1.0.1
kubectl rollout status deployment/app-deployment
```

---

## API Endpoints


| Method | Path           | Description                       |
| ------ | -------------- | --------------------------------- |
| GET    | `/api/records` | Returns all product records       |
| GET    | `/healthz`     | Health check (used by K8s probes) |
| GET    | `/`            | Same as `/api/records`            |


---

## Local Development (optional)

```bash
cd services/records-api
pip install -r requirements.txt

export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=products_db
export DB_USER=postgres
export DB_PASSWORD=<password>

python run.py
```

The API listens on `http://localhost:5000`.

---

## Cleanup

```bash
kubectl delete -f manifests/api/
kubectl delete -f manifests/database/
```

