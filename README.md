# SmartChurn AI — Capstone Project

Self-service ML training, deployment, and MLOps platform. See [PROBLEM.md](./PROBLEM.md) for the full specification and milestones.

## Start here

SmartChurn is currently a scaffold. Start at Step 0 of the [learning path](./docs/LEARNING_PATH.md), which takes both teammates from their first PR to a verified cloud deployment and maps the labs to the CDAC syllabus. Use [PROBLEM.md](./PROBLEM.md) for the app requirements and the instructor PDF for the original brief.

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
