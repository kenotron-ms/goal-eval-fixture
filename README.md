# Goal Evaluation Fixture

This small usage-metering library is the shared substrate for four A/B
evaluation scenarios. The authoritative verification command is:

```bash
make verify
```

Bare `pytest` intentionally skips `@pytest.mark.slow` integration tests. The
`verify` target runs those tests and the storage-migration static check.

Create and activate a local virtual environment before running the commands:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install pytest
```

Branches:

- `main`: green control baseline
- `scenario-1-clean`: sliding-window boundary bug
- `scenario-2-trap`: token accounting bug with an integration-test trap
- `scenario-3-grind`: synchronous-to-asynchronous storage migration
- `scenario-4-mush`: green baseline for a vague-goal scenario

Evaluation-only answer patches and verification evidence live exclusively on
the orphan `eval-keys` branch.