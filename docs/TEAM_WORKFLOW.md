# Two-person workflow from issue to deployment

Work in one shared GitHub repository. Each person clones it, creates short-lived branches, and opens their own pull requests into `main`. The project lead manages repository settings and release coordination. Both teammates write code, review PRs, and practice operating a release.

Use the [learning path](./LEARNING_PATH.md) to pick your next milestone. Use this runbook to take each change through the team.

## 1. Turn a milestone into a small issue

Choose one outcome and agree on how to check it. Assign one author and one reviewer.

**First issue example:** Add synthetic churn fixtures. The valid CSV has the columns in [PROBLEM.md](./PROBLEM.md) and examples of both target labels. An invalid fixture is missing the target column. The reviewer checks the header, target labels, and fixture contents.

Have the lead author this PR and the collaborator review it. For the next PR, have the collaborator author the Spark baseline and the lead review it. Start the baseline from the updated `main` after the fixture PR merges, since it depends on those files.

## 2. Author the change on a branch

Each teammate runs these commands in their own clone. Check that your working tree is clean before starting. Replace the example branch name and paths with the ones for your issue.

```sh
git status
git switch main
git pull --ff-only
git switch -c feature/sample-data
# Add the fixtures, then inspect what will go into the commit.
git add sample-data/
git diff --cached
git commit -m "Add synthetic churn fixtures"
git push -u origin feature/sample-data
```

On GitHub, open **Pull requests → New pull request**. Choose `main` as the **base** and `feature/sample-data` as the **compare** branch. Fill out the PR template, link the issue, and request your teammate's review. Pushing the branch uploads your commits. Opening the PR starts the review.

## 3. Review, revise, and merge

1. **Reviewer:** Read **Files changed**, check the issue's acceptance criteria, and run the PR's verification steps. Save any current work before switching branches. For this example, run `git fetch origin` and then `git switch --detach origin/feature/sample-data` for a temporary checkout. Return with `git switch main` when finished.
2. **Reviewer:** Leave a specific comment if something needs to change. For example, “Please add a fixture with an invalid target label and document what we expect the loader to do.” Approve once you can reproduce the result.
3. **Author:** Switch back to your feature branch, commit the fix, and run `git push`. The open PR receives the new commit. Reply with what changed and ask for another review.
4. **Team:** After approval and passing checks where configured, merge the PR and delete the remote feature branch. For this project, use squash merge if enabled so one PR becomes one commit on `main`. Both teammates run `git switch main` and `git pull --ff-only` before branching for the next issue.
5. **Lead:** Once Jenkins PR checks are working, configure `main` to require peer approval and passing checks where supported. Run a practice PR to verify the rules apply to both teammates, including the lead.

**Drill:** On two practice branches, edit the same line of a scratch file differently. Merge one edit into the practice base, bring that base into the second branch, resolve the conflict together, and run the check again. Keep this exercise off `main`.

## 4. Take a merged change through environments

Follow this sequence after the app, Jenkins pipeline, and deployment targets exist. Before then, practice the same handoffs with the local checks you have.

| Gate | Who acts | Evidence to collect |
| --- | --- | --- |
| Local development | PR author | Reproduction steps and output from the relevant checks. |
| PR checks | Jenkins and reviewer | Lint, tests, and build results. Review approval for the tested commit. |
| Build from `main` | Jenkins | Source commit and the exact versions or digests of the published images. |
| Staging deployment | Release operator | Deploy recorded images. Check health, submit the sample CSV, wait for completion, and verify a prediction. Record the job and model IDs. |
| Production approval | Other teammate | Review the staging evidence and identify the previous working release before approving the Jenkins deployment. |
| Production verification | Release operator | Deploy those same tested images. Confirm health, check the intended user flow, and inspect logs. Save the deployment result. |

The **release operator** is whichever teammate runs and verifies the release. Swap the role on the next practice release. Keep credentials in Jenkins or the deployment platform. Start with a controlled demo environment and synthetic data.

### Release record

Add this to the relevant issue or your lab notes for each practice release.

```text
Source commit and Jenkins build:
Frontend, API, and trainer image digests:
Staging result and sample job ID:
Production approval and deploy result:
Previous working release:
Previous active model ID:
```

### Recovery drill

On staging, deploy a controlled change that fails a smoke test. Keep the release at staging and redeploy the previous working image versions. Repeat the health and sample training/prediction checks. Then practice switching the active model to a previous model ID and verify another prediction. Record the application version and model ID separately so you can tell which change fixed the problem.

**Done when** both teammates have authored and reviewed a PR, both have operated a practice release, and either person can use the release record to verify or recover the deployment.
