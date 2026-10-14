# Deploy Model Weather on Streamlit Community Cloud

Use repository `SARAHKAMYAR/model-weather`, branch `main`, entrypoint `demo.py`, and **Python 3.14** in Advanced settings. Do not leave the Python version at a platform default. No secrets are required.

## How dependencies are selected

Community Cloud recognizes the root `requirements.txt`. It enables `--require-hashes` and includes `requirements-demo.lock.txt`, which pins Streamlit and every transitive dependency. Root `uv.toml` also requires hashes when Community Cloud uses uv rather than pip; older uv versions ignore the requirements-file flag, so the separate setting is important. The lock is resolved for Python 3.14 across platforms, including Linux-only `watchdog` with hashes. `requirements-core.txt` is the source for the original notebook/CLI dependencies; `requirements-demo.txt` adds Streamlit and the platform-documented protobuf constraint. `requirements.lock.txt` remains the lightweight base-only install.

For a fresh local demo environment:

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
python -m pip check
python -m unittest discover -s tests -v
python scripts/run_demo.py
```

For only the notebook/CLI, install `requirements.lock.txt` instead. Select that environment as the notebook kernel. There are no package-install cells in the notebook.

## Server configuration

Committed `.streamlit/config.toml` binds to `0.0.0.0` for hosted access, retains CORS and XSRF protections, hides detailed browser errors, and limits message/upload sizes. No upload widgets exist. For local use, **use `python scripts/run_demo.py`**, which always overrides the binding to `127.0.0.1`. Direct `streamlit run demo.py` without the loopback flag uses the hosted binding and may be accessible on your network. Usage telemetry is disabled locally; Community Cloud may override this setting as documented by the platform.

The application serves only synthetic public data and has bounded controls. It does not use credentials, private documents, uploads or model deserialization. The public demo is intentionally accessible without login. Platform resource limits still apply; this small app has no application-level multi-user rate limiter.

## Refresh and validate the lock

Install `uv==0.11.0` in a development environment (not as an app dependency), then:

```bash
uv pip compile requirements-demo.txt --python-version 3.14 --universal --generate-hashes --output-file requirements-demo.lock.txt
```

Universal resolution prevents host-specific dependencies being omitted. Validate on **Linux and Python 3.14**, using the same commands as CI:

```bash
python -m pip install --require-hashes -r requirements-demo.lock.txt
python -m pip install --require-hashes -r requirements.txt
python -m pip check
python -m pip install pip-audit==2.10.1
python -m pip_audit --disable-pip --no-deps -r requirements-demo.lock.txt --timeout 30
python -m unittest discover -s tests -v
sh scripts/scan_secrets.sh
gitleaks git . --config .gitleaks.toml --redact=100 --no-banner --log-opts='--all'
```

Do not remove hash checking to fix an install failure. Regenerate and review the complete lock instead.

## Exact publication sequence (manual)

1. Review `git diff`, including the notebook changes. The pre-existing local notebook outputs were preserved while the install cell was removed and setup guidance added.
2. Run the checks above and commit only the intended project changes when ready. No commit or push is performed by these instructions automatically.
3. Push your reviewed commit to GitHub `main`. Wait for **Security and experiment checks** to pass, including the Linux demo installation, audit and UI checks. Do not deploy a failing commit.
4. In Streamlit Community Cloud, choose **Create app** and select `SARAHKAMYAR/model-weather`, `main`, `demo.py`.
5. In **Advanced settings**, explicitly select **Python 3.14**. Leave secrets empty. Review the app's public visibility deliberately.
6. Deploy. Check the dependency/build logs, load the public URL, move the noise slider to 0%, 20% and 80%, change the seed, and inspect a house. At 0%, damaged and clean metrics must match.
7. Add the working public URL to the README only after verifying the hosted app.

Documentation: [dependency discovery](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies), [deployment and Python selection](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy), [platform limitations](https://docs.streamlit.io/deploy/streamlit-community-cloud/status).

## Local verification on 2026-10-15

- Fresh macOS Python 3.14 environment: both pip install commands above passed with hashes; `pip check` passed.
- Explicit Linux x86_64/Python 3.14 resolution succeeded. Hash-verified Linux-target installation succeeded, including watchdog 6.0.0. All 73 installed packages' required dependencies were checked against Linux environment markers; no missing or incompatible requirements were found. Linux pins in the universal lock exactly match the explicit Linux resolution.
- Root deployment requirements installed with uv targeting Linux; committed `uv.toml` was also verified to reject an unhashed requirement. Hash enforcement was not removed.
- All 13 tests passed, including UI controls and deployment configuration checks. Notebook execution completed in the fresh environment; its verified copy was kept in scratch storage so your existing notebook outputs were not replaced. A sandbox-related process-inspection warning occurred during kernel shutdown after successful execution.
- pip-audit reported no known advisories across 73 applicable packages, none skipped. Directory/staged-input and full available Git history scans reported no detected secrets. The existing reviewed Pydeck exception was unchanged; no new ignores were added.
- Native Linux runtime execution and actual Community Cloud installation/hosting have not run here: this machine is macOS and no Docker daemon was available. Linux target package installation is not equivalent to executing the application on Linux. CI includes the native Linux install, audit and tests and must pass after your manual push.

No commit, push or deployment was performed.
