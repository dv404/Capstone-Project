# SmartChurn AI — Capstone Project

Self-service ML training, deployment, and MLOps platform. See [PROBLEM.md](./docs/PROBLEM.md) for the full specification and milestones.

## Start here

SmartChurn is currently a scaffold. Start at Step 0 of the [learning path](./docs/LEARNING_PATH.md), which takes both teammates from their first PR to a verified cloud deployment and maps the labs to the CDAC syllabus. Use [PROBLEM.md](./docs/PROBLEM.md) for the app requirements and the instructor PDF for the original brief.

Use the [team workflow](./docs/TEAM_WORKFLOW.md) for the two-person walkthrough from your first issue and PR to a staged release and rollback drill.

Use the [lab workbook](./docs/LAB_WORKBOOK.md) for syllabus evidence, failure drills, and advanced DevOps and MLOps practice.

## Structure

```text
Capstone-Project/
├── frontend/          # ReactJS app + Nginx config + Dockerfile
├── backend/           # FastAPI app + pytest suite + Dockerfile
├── spark-trainer/     # PySpark MLlib trainer + pytest suite + Dockerfile
├── sample-data/       # Sample customers.csv + optional generator script
├── docker-compose.yml # Multi-container local/staging stack
├── Jenkinsfile        # Multi-agent CI/CD pipeline
├── docs/              # Problem statement, learning path, and team workflow
└── README.md
```

## Work Logs

- [Lakshit's Work — PySpark Setup & Parallel Cluster](docs/Lakshit_work.md)

**Latest Output (`./spark-trainer/run-churn.sh`):**

![Churn Counts Output](docs/images/lakshit_05_run_churn_output.jpg)

**In a nutshell:** Set up PySpark locally and in a multi-node Docker Compose cluster (`spark-master` + 2 workers), validated `customers.csv` with an explicit schema, and ran a parallelized churn aggregation job via `spark-trainer/churn_counts.py` and `spark-trainer/run-churn.sh`.
