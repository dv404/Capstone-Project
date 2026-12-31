# SmartChurn engineering lab workbook

Follow the [learning path](./LEARNING_PATH.md) for milestone order and the [team workflow](./TEAM_WORKFLOW.md) for PRs and releases. Use this workbook to practice and assess each skill. The implementation commands and routes below are exercises or checks to use once the corresponding service exists. Record your actual runtime versions, ports, commands, and results as you build.

## How to train as a pair

For each lab, one teammate implements and the other reproduces the result from the PR. Swap roles for the next lab. Before running a failure drill, predict what you expect to see. Use disposable fixtures and local or staging resources for drills.

For every lab, save the issue or PR link, the Git commit, the command or request, expected and actual output, and one thing you learned from the failure. Redact credentials and customer data. The reviewer should be able to repeat the run from that record.

## Course coverage and evidence

| CDAC sessions | Practical competency | Evidence to keep |
| --- | --- | --- |
| 1–2 | Spark session and context, transformations and actions, DataFrames, pair RDDs, partitions, shuffle, persistence, broadcast variables, cluster submission, Hadoop Streaming | Run a keyed count with RDDs and DataFrames, compare results, and submit one small job to a cluster. Save the course Hadoop Streaming output. |
| 3–4 | Explore data and build an ETL job | Report row counts, missing values, duplicates and label balance. Clean a fixture with a known defect and verify the output. |
| 5–6 | Kafka producers, consumers, Spark Structured Streaming, Kafka Connect | Trace an app job across topics, restart a checkpointed streaming query, and show a separate connector transferring records to a sink. |
| 7–8 | MLlib, deep learning lab, FastAPI serving | Compare two MLlib runs, save and reload a fitted model, run the course deep learning exercise, and call the prediction API. |
| 9–10 | Spark SQL, JDBC, Bash and Python workflows | Produce the same aggregate from file and database fixtures. Make a validation step fail and show how the workflow stops and recovers. |
| 11–12 | Git and GitHub | Show each person's authored PR, peer review, and conflict resolution. Create a disposable GitHub repo from the command line for the syllabus exercise. |
| 13–14 | Docker builds, networking, storage and inspection | Build an image, inspect logs and resource usage, verify container-to-container requests, and show that saved models survive a restart. |
| 15–16 | Kubernetes nodes, Pods, Deployments, Services and rolling updates | Deploy the API, inspect a rollout, break readiness with a test change, and undo the rollout. |
| 17–18 | Jenkins CI/CD | Show separate agents, a failed check, a passing release build, published image identities, staging smoke tests and an approval gate. |
| 19–22 | Cloud providers, architecture, service models and monitoring | Draw the deployed service boundaries. Compare IaaS, PaaS and SaaS, then demonstrate the hosted analyst flow and inspect resource usage. |
| 23–26 | Cloud deployment, compute, pricing and managed ML | Deploy one release, record resources and costs, and compare managed ML training, tracking and serving options on the three providers. |

## Lab 1. Turn data into a reproducible model

1. Make a small synthetic CSV with both labels and a separate fixture with invalid input. Validate schema, labels and row counts. Compare a DataFrame summary to a Spark SQL query over the same data.
2. Split the valid fixture before fitting preprocessing. Keep the held-out split fixed when comparing classifiers. Record the dataset identifier, code commit, seed, runtime versions, parameters, row counts, class balance and held-out metrics. Compare with a simple majority-class baseline. Use precision and recall alongside the brief's metrics to discuss which mistakes matter.
3. Save the fitted pipeline and reload it in a fresh process. Predict with the same customer payload locally and through FastAPI. Compare label and probability within an agreed numerical tolerance.
4. Try a missing column, an invalid label and an unseen category. Record where each is caught and why. Keep preprocessing in the saved pipeline so serving uses the same transformations that were fitted during training.

**Pass:** Your teammate can reproduce the split and metrics within an agreed tolerance, reload the artifact, and explain why synthetic fixtures test the pipeline but cannot measure real churn performance.

## Lab 2. Debug the job flow and streaming

1. Draw the request path from browser to API, Kafka, Spark, artifact storage and back to the browser. Mark who owns retries and the final job status. Pick one job ID and trace it in logs and events.
2. Submit a valid input, then a malformed input or a job that fails during training. Verify the browser receives a terminal result. Refresh after the run and check that the status can still be retrieved.
3. In a test setup, deliver the same job ID twice. Verify there is one published model for that ID. Restart the worker during a test run and document what the system actually does with unfinished work.
4. Consume status events with Structured Streaming and save checkpoint state. Stop and restart the query. Compare emitted results against the original events. For the Kafka Connect lab, route a small synthetic event stream to a sink and verify the output independently.

**Pass:** Your teammate can identify the failing component using a job ID and explain the distinct roles of the producer, broker, trainer, stream processor and connector.

## Lab 3. Verify a deployment through Jenkins

1. Define the pipeline before writing it. PR jobs run lint, tests and builds. A trusted build from `main` publishes the versioned images. A staging job deploys those images and runs an application smoke test. The production gate uses the recorded versions and requires approval.
2. Run the checks locally, then introduce an intentional test failure on a practice branch. Confirm Jenkins reports it on the PR, correct it, and verify the passing run. Show which tests ran on each agent. Practice diagnosing a missing dependency using the Jenkins log.
3. In the staging smoke test, use a configured base URL and a small fixture. Start with these checks once the documented endpoints work:

   ```sh
   curl -fsS --max-time 10 "$SMARTCHURN_STAGING_URL/health"
   curl -fsS --max-time 30 \
     -F 'file=@sample-data/customers.csv' \
     "$SMARTCHURN_STAGING_URL/api/train/upload"
   ```

   Save the returned job ID. Poll the job endpoint with a deadline, fail on a terminal error or timeout, and send a prediction using the model just trained. Assert response fields in the smoke-test script so an HTTP success alone cannot pass the release.
4. Record the deployed image digests, staging outcome and approval. Have your teammate verify that production received the same artifacts. Use the [release record and recovery drill](./TEAM_WORKFLOW.md#release-record) to rehearse rollback.

**Pass:** Show a red PR, a green build, a real staging training/prediction result, and a release you can trace back to a commit.

## Lab 4. Operate a Kubernetes and cloud release

1. On a local Kubernetes cluster, inspect the nodes and deploy the API and frontend. Expose the intended routes with Services. Set readiness checks and resource requests. Observe a good rollout, then change readiness on a test deployment and inspect events.
2. For an API Deployment named `api`, practice the commands below in your test namespace. Set your context and namespace explicitly before the lab.

   ```sh
   kubectl get nodes
   kubectl get deployments,pods,services
   kubectl rollout status deployment/api --timeout=120s
   kubectl describe deployment/api
   kubectl logs deployment/api
   kubectl rollout undo deployment/api
   kubectl rollout status deployment/api --timeout=120s
   ```

3. Deploy one tested release to a controlled cloud environment. Draw where traffic enters, where Kafka and Spark run, and where files and model artifacts persist. Record compute, storage, network and cost. Check that the demo user can complete the flow and internal services remain private.
4. Rehearse recovery on staging. Record symptoms, affected job IDs, the first diagnostic command, what you changed, and how you confirmed recovery. Clean up temporary cloud resources and verify the resources you intended to remove are gone.

**Pass:** Each teammate can perform the deployment and recover a failed release using the written steps.

## Lab 5. Practice MLOps beyond the syllabus

1. **Track lineage.** Pick one prediction and trace it to the active model ID, training run, dataset version, code commit and held-out evaluation. Protect access to original data. Define who can promote a model and record the reason for the decision.
2. **Set a promotion policy.** Pick an evaluation threshold and justify it using the cost of missed churn and unnecessary interventions. Evaluate the candidate and incumbent on the same held-out data. Test a candidate that fails your criteria and show that the current model stays active.
3. **Observe the system and the model.** Log job ID, stage, duration, terminal status and model ID. Track job failures, queue delays and prediction latency. Compare missing-value rates, unknown-category counts and score distributions over two synthetic batches. Explain what you can measure immediately and what requires later observed churn labels.
4. **Recover deliberately.** Practice app rollback, model rollback and artifact restore as three separate exercises. After each, verify a known prediction and record the app version and model ID. When adding schema changes or retraining later, include a compatibility and rollback check in the PR.

**Pass:** Your teammate can explain why a candidate was promoted, trace a prediction to its model, and restore the previous model during a staging drill.

## Extensions after the core demo

Pick one based on an operational problem you observed. Write down how you'll measure the improvement before implementing it.

- **Infrastructure as code:** Describe the staging infrastructure in version-controlled configuration, review a plan in a PR, and recreate the environment without copying credentials into Git.
- **Supply chain:** Generate a software bill of materials and scan the released images. Record what you fixed and why the release policy allows the remaining findings.
- **Performance:** Establish job throughput and prediction latency with a small repeatable load test. Use metrics and resource stats to explain one bottleneck and measure a fix.
- **Model release safety:** Evaluate a candidate on representative data or replay traffic offline, define a rollback trigger, and show which metrics would drive a gradual rollout.
