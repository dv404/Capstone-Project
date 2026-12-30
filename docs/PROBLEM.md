# SmartChurn AI — Team Capstone Problem Statement

> **Self-Service ML Training, Deployment & MLOps Platform**
> Based on `CAPSTONE_PROJECT.pdf` — adapted for a **2-person team** to learn **DevOps**, **MLOps**, and **Git collaboration** hands-on.

---

Use the [learning path](./docs/LEARNING_PATH.md) for the order of work, verification steps, and CDAC labs beyond the capstone rubric.

## 1. The Problem

Subscription businesses (telecom, SaaS, streaming) lose revenue to **customer churn**. Analysts want a self-service web platform where they can:

1. Upload a customer CSV (or point to a remote S3 / HTTP dataset URL).
2. Trigger an ML training job without writing Spark code.
3. Watch training progress in real time.
4. Compare trained models, promote a model to production, and run live churn predictions.

As a **2-person team**, your job is to build **SmartChurn AI** end-to-end while treating it like a real engineering project: clean Git workflows, automated CI/CD, containerization, and practical MLOps lifecycle practices.

---

## 2. Core Tech Stack (Same Level as Spec)

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend** | ReactJS (served by Nginx in Docker) | 3-screen self-service UI (Upload/Config, Live Monitor, Prediction & Model Registry) |
| **API Gateway** | FastAPI + Uvicorn + WebSockets | Input validation, Kafka producer/consumer, model serving, `/health` endpoint |
| **Event Bus** | Apache Kafka (KRaft mode, single-node) | Decouples API from training via `training-jobs` and `training-status` topics |
| **ML Engine** | PySpark (MLlib) | Distributed preprocessing, training, evaluation, and saving `PipelineModel` |
| **Storage** | Shared Docker Volumes (optional MinIO for `s3a://`) | Dataset uploads (`/data/uploads/`) and model artifacts (`/models/`) |
| **Containers** | Docker & Docker Compose | One-command local/staging stack (`docker compose up -d --build`) |
| **SCM & CI/CD** | Git / GitHub + Jenkins (multi-agent) | Branching, PRs, webhooks, parallel CI (`nodejs` + `python-pip`), Docker build/push, staging deploy |

---

## 3. What You Will Learn

### DevOps Concepts
- **Git & GitHub Collaboration:** Protected `main` branch, feature branches, Pull Requests, peer code reviews, rebase/merge, and resolving merge conflicts.
- **Containerization:** Multi-stage Dockerfiles (`frontend`, `api`, `spark-trainer`), volume mounts, healthchecks, and Docker Compose networking.
- **CI/CD Pipelines:** Multi-agent Declarative `Jenkinsfile` (`nodejs` and `python-pip` agents), parallel lint/test/build stages, Docker Hub image tagging (`${BUILD_NUMBER}` + `latest`) using credentials, staging deployment, smoke tests, and manual approval gate for production.

### MLOps Concepts
- **Data Validation & Dual-Path Ingestion:** Schema/column checks, handling missing values, supporting both small direct CSV uploads (`< 50 MB`) and remote URLs (`s3a://` or `http(s)://`).
- **Reproducible Training Pipelines:** PySpark `Pipeline` (`Imputer` → `StringIndexer` → `OneHotEncoder` → `VectorAssembler` → `StandardScaler` → Classifier) with a fixed seed (`seed=42`).
- **Experiment Tracking & Model Registry:** Saving each trained model under `/models/{job_id}/` along with a `metadata.json` containing hyperparameters, algorithm, dataset source, timestamps, and evaluation metrics (`accuracy`, `f1_score`, `auc_roc`, `train_rows`, `test_rows`, `duration_sec`).
- **Model Promotion & Serving:** Maintaining a `/models/latest` pointer (or active model selection) so FastAPI serves predictions from the chosen/latest model without retraining.
- **Observability & Failure Handling:** Real-time progress events over Kafka + WebSockets, plus emitting `FAILED` status with error details so the UI never hangs.

---

## 4. Team Collaboration & Git Workflow

No fixed role split—everyone can practice **all parts** of the stack (ML, backend, frontend, Docker, and Jenkins) and keep updating the repo together.

### Git Branching Workflow (Required)
- `main` is **protected** — no direct pushes allowed. Changes must go through a Pull Request with passing CI checks and peer review.
- Create short-lived feature branches for whatever you're working on (e.g., `feature/sample-data`, `feature/spark-pipeline`, `feature/kafka-api`, `feature/model-registry`, `feature/ui-upload`, `feature/ui-monitor`, `feature/docker-compose`, `feature/jenkins-pipeline`).
- Open Pull Requests and review each other's changes before merging.
- **Conflict Practice:** Intentionally coordinate one small shared file edit (e.g., `README.md` or `.env.example`) on parallel branches so you can practice resolving a merge conflict cleanly.

---

## 5. Dataset Schema (`customers.csv`)

| Column | Type | Example | Description |
| :--- | :--- | :--- | :--- |
| `customer_id` | String | `CUST-1001` | Unique identifier (excluded from features) |
| `tenure_months` | Integer | `14` | Months subscribed |
| `monthly_charges` | Float | `79.50` | Monthly bill amount ($) |
| `total_charges` | Float | `1113.00` | Cumulative spend |
| `support_tickets` | Integer | `3` | Support tickets in last 90 days |
| `contract_type` | String | `Month-to-month` | `Month-to-month`, `One year`, or `Two year` |
| `payment_method` | String | `Electronic check` | Payment method category |
| `churned` | Integer (`0`/`1`) | `1` | Target label (`1` = Churned, `0` = Retained) |

---

## 6. Kafka Event Contracts

Agree on these JSON shapes early so both teammates can build and test in parallel:

### Topic 1: `training-jobs` (FastAPI → PySpark)
```json
{
  "job_id": "job-20261230-9f4a",
  "source_type": "upload",
  "dataset_location": "/data/uploads/job-20261230-9f4a.csv",
  "target_column": "churned",
  "algorithm": "random_forest",
  "test_split": 0.2,
  "requested_at": "2026-12-30T10:15:00Z"
}
```
*(For remote datasets, `source_type` is `"s3"` or `"http"` and `dataset_location` is the URI/URL.)*

### Topic 2: `training-status` (PySpark → FastAPI → ReactJS)
Progress stages: `LOADING` (15%) → `PREPROCESSING` (35%) → `TRAINING` (65%) → `EVALUATING` (85%) → `COMPLETED` (100%) or `FAILED`.

```json
{
  "job_id": "job-20261230-9f4a",
  "status": "COMPLETED",
  "progress": 100,
  "message": "Model saved to /models/job-20261230-9f4a",
  "metrics": {
    "accuracy": 0.914,
    "f1_score": 0.892,
    "auc_roc": 0.941,
    "train_rows": 8000,
    "test_rows": 2000,
    "duration_sec": 18.4
  },
  "updated_at": "2026-12-30T10:16:10Z"
}
```

---

## 7. Required API Endpoints (FastAPI)

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `POST` | `/api/train/upload` | Accepts CSV (`< 50 MB`), validates header/extension, saves to `/data/uploads/`, publishes to `training-jobs`, returns `202` + `job_id`. |
| `POST` | `/api/train/url` | Accepts `{ "dataset_url", "target_column", "algorithm", "test_split" }`, validates `s3://`, `s3a://`, or `https://`, publishes to `training-jobs`, returns `202` + `job_id`. |
| `WS` | `/ws/jobs/{job_id}` | Streams real-time `training-status` events from Kafka to ReactJS. |
| `GET` | `/api/jobs/{job_id}` | REST fallback returning latest status and metrics for a job. |
| `GET` | `/api/models` | Lists all trained models from `/models/*/metadata.json`. |
| `POST` | `/api/predict` | Runs inference using a specified `model_id` (or latest) and returns `{ "prediction": 1, "probability": 0.82 }`. |
| `GET` | `/health` | Healthcheck for Docker Compose and Jenkins smoke tests. |

---

## 8. Repository Structure

```text
Capstone-Project/
├── frontend/             # ReactJS app + Nginx config + Dockerfile
├── backend/              # FastAPI app + pytest suite + Dockerfile
├── spark-trainer/        # PySpark MLlib trainer + pytest suite + Dockerfile
├── sample-data/          # Sample customers.csv + optional generator script
├── docker-compose.yml    # Kafka (KRaft), optional MinIO, spark-trainer, api, frontend
├── Jenkinsfile           # Multi-agent Declarative CI/CD pipeline
├── PROBLEM.md            # This problem statement
└── README.md             # Setup & usage instructions
```

---

## 9. Step-by-Step Milestones (100 Points)

| Milestone | Scope | Points |
| :--- | :--- | :---: |
| **M1: Repo, Data & ML Pipeline** | Branching setup, `customers.csv`, PySpark MLlib pipeline (local CSV + S3/HTTP), saves `PipelineModel` + `metadata.json`, `pytest` unit tests. | **25** |
| **M2: Event-Driven API & Serving** | FastAPI upload/URL endpoints, Kafka producer/consumer, WebSocket live progress, `/api/models` registry, `/api/predict` inference, `/health`. | **25** |
| **M3: ReactJS UI & Containerization** | 3-screen ReactJS UI (Upload/Config, Live Monitor, Prediction & Registry), Dockerfiles for all services, single-command `docker compose up -d --build`. | **25** |
| **M4: Git Collaboration & Jenkins CI/CD** | Clean PR history with peer reviews, multi-agent `Jenkinsfile` (`nodejs` + `python-pip`), Docker build/push, staging deploy + smoke test, manual prod approval gate. | **25** |
| **Total** | | **100** |

---

## 10. Definition of Done

Your team is done when:
- [ ] `docker compose up -d --build` starts the full stack cleanly on a fresh clone.
- [ ] Uploading `sample-data/customers.csv` in the UI trains a model end-to-end and streams live progress (`0% → 100%`) over WebSocket.
- [ ] Remote URL training (`http(s)://` or `s3a://` via MinIO) works without uploading through the browser.
- [ ] Trained models appear in the Model Registry with metrics, and `POST /api/predict` returns churn risk + probability.
- [ ] `Jenkinsfile` runs frontend & backend/Spark checks in parallel, builds/pushes tagged Docker images, runs staging smoke tests against `/health`, and pauses for manual approval on `main`.
- [ ] Both teammates have merged Pull Requests and peer reviews visible in GitHub history.
