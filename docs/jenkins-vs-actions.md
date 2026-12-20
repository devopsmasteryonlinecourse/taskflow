# Jenkins vs GitHub Actions for TaskFlow

This compares the Lab 5 `Jenkinsfile` with `.github/workflows/ci.yml`. Both
check out the code, install dependencies, run the unit tests, publish the
results and package the app.

| Aspect | Jenkins (Lab 5) | GitHub Actions (Lab 6) |
|---|---|---|
| Where the pipeline is defined | `Jenkinsfile` (declarative Groovy) in the repository; the job, trigger and credential are configured in the Jenkins UI | `.github/workflows/ci.yml` (YAML) in the repository; triggers are part of the file |
| What starts a run | SCM polling every two minutes (`H/2 * * * *`) | `push` and `pull_request` events on main, plus `workflow_dispatch` for manual runs |
| Where the steps run | The built-in node on devops-lab | GitHub-hosted `ubuntu-latest` runners, a fresh VM for every job |
| Python versions tested | The devops-lab system Python only | 3.11, 3.12 and 3.13 in parallel through a matrix |
| Dependency caching | The `.venv` folder left in the Jenkins workspace | `actions/setup-python` with `cache: pip`, keyed on `requirements*.txt` |
| Test results | `junit` step: trend graph and per-test results in Jenkins | JUnit XML uploaded as a `test-results-<version>` artifact for each matrix job |
| Build package | `taskflow-<build>.tar.gz` stored with `archiveArtifacts` | `taskflow-<run>.tar.gz` stored with `actions/upload-artifact` |
| Credentials and secrets | Jenkins credential store (`github-pat`) | Encrypted repository secret (`STAGING_API_KEY`), masked in logs |
| Approval before deployment | Needs an `input` step or extra plugins | `staging` environment with a required reviewer |
| Merge gate | None by itself | Branch protection requires the three `test` checks before merging to main |
| Server to install and maintain | Java, Jenkins, plugins and updates on devops-lab | None; GitHub runs the service |
| Memory used on devops-lab | Several hundred MB for the Jenkins JVM, all the time | None |

## Recommendation

TaskFlow uses GitHub Actions from Lab 6 onward. The workflow lives next to the
code, runs on every push and pull request without polling, tests several
Python versions in parallel, and adds required checks and environment
approvals with no server to maintain. Jenkins is stopped and disabled on
devops-lab to free memory for Docker, Kubernetes and the monitoring stack in
later labs. The `Jenkinsfile` stays in the repository as a record of the
Lab 5 pipeline.
