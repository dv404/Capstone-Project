# SmartChurn AI learning path

Build the app in small releases. In each PR, explain the concept in your own words, show a successful run and a failure case, and have your teammate reproduce the result. Swap who writes and reviews the next PR. Keep short lab notes with the commands, what you observed, and anything you would change.

The instructor PDF defines the capstone. [PROBLEM.md](./PROBLEM.md) describes the two-person implementation. This guide adds practice for the CDAC *AI Compute Platforms, Applications & Trends* module. The session ranges below follow the five-page PGCP-AI August 2026 syllabus. The labs are proposed work.

Use the [lab workbook](./LAB_WORKBOOK.md) for detailed exercises, verification, and an evidence checklist by syllabus session.

## 0. Set up the repository and first PR

**Sessions 11–12 · Git and GitHub**

Follow the [team workflow](./TEAM_WORKFLOW.md) for the first two PRs, including how to review locally, respond to feedback, and merge.

- Both teammates clone the repository, check `git status`, and pull `main`. Add a synthetic sample dataset and agree on the CSV schema and Kafka message fields in the first shared PR. Include a clean CSV and small deliberate failure fixtures such as a missing column and an invalid target label.
- Keep `main` as the permanent branch. Create a short-lived branch from current `main` for each task. For example, after checking that your working tree is clean:

  ```sh
  git switch main
  git pull --ff-only
  git switch -c feature/sample-data
  # Make and review your changes locally.
  git add sample-data/
  git diff --cached
  git commit -m "Add synthetic churn data fixtures"
  git push -u origin feature/sample-data
  ```

- Open a pull request against `main`, use the PR template, and ask your teammate to review it. Merge after review and passing checks where configured. Delete the feature branch after merging. Practice resolving a conflict on two throwaway branches that change the same line before doing it on shared work.
- Make a small PR checklist or issue board using the milestones below. Once the Jenkins PR checks are reporting consistently, have a repo admin configure `main` to require a PR, peer approval, and those checks. Test enforcement with a draft PR and then a passing PR. Practice the syllabus's command-line repository creation exercise with a disposable practice repo.

**Done when** each teammate has opened and reviewed a PR, and both can explain the difference between their local branch, its remote counterpart, and the PR.

## 1. Train and predict locally

**Sessions 1–4, 7–10 · Spark, ETL, SQL, MLlib, FastAPI**

1. Use PySpark on the sample CSV. Define types explicitly, count records, inspect missing values and the distribution of `churned`, then write one grouped summary with both DataFrames and Spark SQL. Inspect a query plan and explain where a shuffle can occur.
2. Start with one classifier. Split before fitting any imputation, encoding, or scaling. Keep `customer_id` out of the feature vector, record the split seed, and evaluate on the held-out split. Persist the fitted pipeline and metadata with the dataset identifier, job ID, parameters, versions, and metrics. Treat synthetic-data metrics as test output.
3. Reload the saved pipeline in a fresh process and predict from one customer record. Add FastAPI `/health` and `/api/predict`. Test valid and invalid input, and confirm the API prediction matches the saved-model prediction for the same record.
4. Add the second classifier and remote ingestion after the local path works. Use a controlled HTTPS source or a private S3-compatible bucket with a small fixture before testing scale. Enforce size and time limits, restrict remote sources and redirects before exposing URL ingestion, and keep credentials out of requests, logs, and Git.

**Done when** your teammate can reproduce CSV → saved model → API prediction, and invalid data fails with a useful message.

## 2. Run training as a background job

**Sessions 5–6 · Kafka and Spark integration**

1. Send a training request to Kafka and return a job ID from FastAPI. Run the trainer separately. Send stage and terminal status events with the same job ID. Use the agreed event shapes in [PROBLEM.md](./PROBLEM.md).
2. Implement job status lookup and live updates. Preserve the terminal result so a browser that reconnects after training can still display it. Use job IDs to handle redelivery without producing duplicate published models. Publish success only after the model and metadata are readable.
3. Add the upload, monitor, and prediction screens. Test a successful run and a failed run in the UI. Add explicit model promotion. Record which model is active and practice switching back to a previous one.
4. For the Spark streaming lab, consume `training-status` with Spark Structured Streaming and count outcomes over a time window. Checkpoint the query, restart it, and observe how it resumes. In a separate Kafka Connect lab, move synthetic status records through an available connector and explain how that differs from the app's producer and consumer.

**Done when** you can trace one job from API to trainer to UI, reconnect and recover its final status, and show what happens when training fails or a request is redelivered.

## 3. Containerize and run from a fresh clone

**Sessions 13–14 · Docker and Docker Compose**

1. Build the API, trainer, and frontend images separately and check each service's logs. Serve the frontend build through Nginx and route API and WebSocket traffic through it.
2. Wire up Kafka and the services in Compose. Use service names inside the container network, put uploads and model artifacts on persistent storage, and add health checks plus dependency retry behavior. Keep local configuration in an ignored `.env` and document sample variable names in `.env.example` as you introduce them.
3. Run `docker compose up -d --build`, inspect `docker compose ps` and `docker compose logs`, and run the sample flow. Restart the stack and verify that completed models are still available. Use container logs and resource statistics to investigate a deliberate startup failure.

**Done when** both teammates can start the stack from a fresh clone using the README and complete the same sample training and prediction flow.

## 4. Build a release with Jenkins

**Sessions 17–18 · CI/CD**

1. Configure Jenkins to receive GitHub events. In the `Jenkinsfile`, run frontend checks on a Node.js agent and backend and Spark checks on a Python agent with the Java runtime required by PySpark. Use a small data fixture for CI. Make one check fail intentionally and confirm the result is visible on the PR.
2. Build and publish frontend, API, and trainer images from the trusted release pipeline. Include the build number from the capstone brief, record the source commit and image digests, and deploy the recorded image versions. Use Jenkins credentials for publishing and deployment. Keep deployment credentials out of untrusted PR jobs.
3. Deploy the release to staging. Run a health check and a sample training request that reaches completion and produces a prediction. Keep a manual approval gate for a production deployment from `main`. Promote the versions that passed staging and record the application release separately from the active ML model.
4. Practice rollback to the previous application release and the previous active model independently. Check that model artifacts and any persistent data are still readable afterward.

**Done when** a PR failure stops the merge, a passing build produces traceable images, staging exercises the actual app, and a teammate can use the release record to reproduce a deployment or rollback.

## 5. Deploy to Kubernetes and a cloud environment

**Sessions 15–16, 19–26 · Kubernetes and cloud**

- **Kubernetes.** Start with a local cluster. Deploy the API and frontend from their built images, expose them with Services, and inspect Pods, events, and logs. Add readiness checks, resource requests, and external configuration. Roll out a second image version, check rollout status, then undo it. Extend the deployment to the trainer when Kafka connectivity and artifact storage are ready.
- **Cloud.** Deploy the working Compose stack to one cloud VM for the IaaS lab. Record the compute, network, storage, and access decisions. Set a budget alert where supported, account for all provisioned resources, and remove temporary resources after the lab. Keep Kafka and internal services private. Use controlled access for the demo and use synthetic data.
- **Operations.** Capture a training job ID in logs and observe the job duration, outcome, and resource usage. Restart one component and verify a new request and a previously saved model. Document how to recover the app and model artifacts.
- **Cloud comparison.** Compare an IaaS VM, a suitable PaaS, and a managed ML platform across AWS, Azure, and GCP using compute, storage, operational work, and estimated cost. Explain what would make SmartChurn a SaaS offering and demonstrate the hosted analyst flow. Record the region and pricing date when you do the exercise.

**Done when** both teammates can explain a Kubernetes rollout from their own lab output and demonstrate a deployed version, its logs, and its recovery steps.

## Companion labs

Use `labs/` when you start implementing these. Include a command or notebook, expected output, and a short explanation for each exercise.

| Syllabus sessions | Exercise | What to show |
| --- | --- | --- |
| 1–2 | Run the course Hadoop Streaming exercise. On churn data, compare a grouped RDD calculation with a DataFrame result. Inspect partitions, compare `groupByKey` and `reduceByKey`, try caching and unpersisting, and demonstrate a broadcast variable. Submit a small job to a Spark cluster. | Matching results, where data shuffled, and evidence of the cluster run. Explain driver, executor, and Spark session. |
| 8 | Run the course's deep-learning exercise and compare its input and training flow with the MLlib baseline. | A repeatable small run, approach used, and a short comparison. |
| 9–10 | Read synthetic customer data from a database via Spark JDBC. Run a SQL summary. Build a Python workflow for the summary and a Bash-driven workflow for ingest → validate → summarize. | Query results, repeatable execution, and a failed-step example. |

## Final demo checklist

- [ ] Start the full stack from a fresh clone and show training progress, metrics, model promotion, and prediction.
- [ ] Show both file upload and controlled remote dataset ingestion.
- [ ] Show a reviewed PR, a failed check, and a passing Jenkins release with exact image versions.
- [ ] Show staging smoke-test results, the approval step, and a rollback.
- [ ] Show a Kubernetes rollout, a cloud deployment, and logs tied to a job ID.
- [ ] Both teammates can demonstrate their own PRs and reproduce the companion labs.
