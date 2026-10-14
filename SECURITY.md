# Security review and local safeguards

Reviewed on 2026-10-14. Scope: this project directory, including source, configuration, documentation, executed notebook and saved outputs. The project was not a Git repository; no historical commits were available. No Docker image, web frontend, API, file uploads, deployed service, RAG system or agent is present. No credentials are required. Authentication, upload limits and document isolation are therefore not applicable to this version.

## Findings and implemented fixes

- Public Python functions previously accepted unbounded dataset sizes and iterable repetition inputs. Validation now bounds rows (100,000), levels (100), seeds (100), runs (1,000) and total predictions (2,000,000), including infinite iterators. These are local workload guards, not a sandbox for hostile callers or arbitrary model objects.
- Enforce expected numeric feature schema, finite values, sensible broad feature bounds, integer seeds and rooms, aligned finite targets, and distinct levels including the baseline. Noise fractions are limited to 0–10 (0–1000%). Validation messages never include rejected input values.
- Reject symlink result directories and output files before writing. Output paths remain fixed inside the project. This protects normal local use, but does not eliminate filesystem races if an attacker can modify this directory concurrently. Use a private, trusted working directory.
- Added `.env.example` with nonsecret example configuration only, `.gitignore` for environment files, credential files and logs, and `.dockerignore` excluding secrets and unnecessary notebook/results content from future build contexts. Ignore files do not remove files already committed.
- `MODEL_WEATHER_ROWS` is read from the environment with validation. The project does not automatically load `.env` files. Example: `MODEL_WEATHER_ROWS=500 python run_experiment.py`. No secret environment variables are invented for an offline experiment.
- Added Gitleaks configuration, a fail-closed pre-commit hook and CI scanning of local files and all fetched Git history. The hook also scans the staged diff so staged content removed from disk is still checked. Scan output is fully redacted; no raw findings are uploaded.
- Added a complete Python 3.14 transitive dependency lock with release SHA-256 hashes. Use `python -m pip install --require-hashes -r requirements.lock.txt`. Hashes detect unexpected artifact changes; they do not prove a dependency is trustworthy.
- CI uses read-only repository permissions, disables persisted checkout credentials, pins actions by commit, sets a 15-minute job timeout, verifies the pinned Gitleaks archive checksum, runs a dependency audit, tests and experiment reproduction. Vulnerability lookups transmit public package names/versions only.
- No project calls to pickle/joblib loading, eval/exec of user data, shell commands with user input, or network-based model loading were found. Notebooks can execute arbitrary Python: only run notebooks you trust. Never deserialize an untrusted model in a later extension.

## Verified results

- Gitleaks 8.30.1 directory scan: no detected secrets in project files, including notebook and results. This is detection coverage, not proof that no secret exists. No credential rotation was indicated by this scan.
- Synthetic, nonfunctional token fixtures: scanner returned failure for both directory and stdin modes; full token values were absent from captured output.
- pip-audit 2.10.1: 53 locked packages audited, zero skipped, no known vulnerabilities reported by the PyPI advisory service at review time. This cannot detect unpublished vulnerabilities.
- A fresh isolated environment installed the complete lock with hash verification. All nine unittest cases also passed there, and the experiment reproduced the same results.
- All nine unittest cases passed (three original experiment checks and six security checks). The clean baseline and all noise-summary values remained unchanged after the code changes.
- Notebook reexecuted successfully with eight code cells and no cell errors. The local sandbox emitted a kernel shutdown process-inspection warning after execution; outputs and tests completed successfully.

CI execution and Linux/Windows installation are not locally verified. Git hooks and history scans cannot be activated or tested against this project's real history until it is a repository. No changes were published, deployed or pushed.

## Manual setup

1. Install Gitleaks 8.30.1 from its official release and verify the release checksum. Put `gitleaks` on PATH.
2. Once this folder is the Git repository root, run `git config core.hooksPath .githooks`, then `sh scripts/scan_secrets.sh`. A missing scanner blocks commits. Hooks can be bypassed; CI is the independent backstop.
3. Place this project at the repository root so `.github/workflows/security.yml` is discovered. If kept in a monorepo, adjust workflow paths and hook working directory explicitly. CI has been authored but not dispatched here.
4. Configure branch protection to require the security checks. Do not provide production secrets to pull-request checks. If a later service needs credentials, inject them through environment variables locally and the host's secret manager in deployment; never commit or log them, put them in frontend code, or embed them in notebook output.
5. Keep notebook servers bound to localhost with authentication enabled. Do not expose a debug kernel/server publicly. This project does not start a notebook server or a deployment.
6. Review and audit dependency updates periodically. The lock was resolved for Python 3.14 on macOS, with platform hashes and macOS/Unix markers; other platforms may need a separately resolved and audited lock.

If a future scan identifies a credential, report only its type and file location, revoke/rotate it with its provider, and replace its use with secret-manager injection. Deleting a file or adding an ignore rule does not revoke a credential. Do not rewrite Git history without separate authorization.

## Optional local Streamlit demo

The later `demo.py` extension adds a local-only server at 127.0.0.1. It has bounded slider and seed controls, no upload widgets, no arbitrary model loading and no secret inputs. Usage telemetry is disabled; CORS/XSRF protections stay enabled. Model state is session-local. A separate hash-verified demo lock is supplied. Public deployment would need a fresh access-control and resource-isolation review.

Demo verification: all 10 tests passed, local server health returned `ok`, Gitleaks reported no leaks, and pip-audit reported no known vulnerabilities across 73 demo-lock packages. `.streamlit/secrets.toml` is excluded from Git and future Docker contexts. The server is local-only and does not provide public-service authentication.

## Deployment preparation update (2026-10-15)

Root `requirements.txt` now selects the full hashed demo lock. The lock includes platform-marked Linux watchdog and was regenerated with Python 3.14 universal resolution. Cloud compatibility constrains protobuf to the platform-documented supported major range. Hosted config binds externally with CORS/XSRF enabled and detailed browser errors hidden; `scripts/run_demo.py` is the safe loopback-only local entrypoint. This supersedes earlier local-only configuration descriptions in this report. See `DEPLOYMENT.md` for manual publication steps and verification limits.

Deployment-preparation verification: fresh hashed pip installation and pip check passed; Linux-target installation and full dependency closure passed; 13 tests passed; audit found no known advisories across 73 applicable packages; secret scans found no leaks. Root `uv.toml` enforces hashes for the alternate cloud installer. Native Linux execution and actual hosted installation remain unverified until CI and manual deployment. No security bypasses or new secret exceptions were introduced.
