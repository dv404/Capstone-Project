# SmartChurn AI — Capstone Project

Self-service ML training, deployment, and MLOps platform. See [PROBLEM.md](./PROBLEM.md) for the full specification and milestones.

## Structure

```text
Capstone-Project/
├── frontend/          # ReactJS app + Nginx config + Dockerfile
├── backend/           # FastAPI app + pytest suite + Dockerfile
├── spark-trainer/     # PySpark MLlib trainer + pytest suite + Dockerfile
├── sample-data/       # Sample customers.csv + optional generator script
├── docker-compose.yml # Multi-container local/staging stack
├── Jenkinsfile        # Multi-agent CI/CD pipeline
├── PROBLEM.md         # Full problem statement & rubric
└── README.md
```
