"""Run a deterministic CSV cache producer or consumer in a Resolve workspace."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

role, manifest_path = sys.argv[1:]
assert role in {"producer", "consumer"}
manifest = json.loads(Path(manifest_path).read_text())
policy = next(p for p in manifest["effective"]["policies"] if p["name"] == "workflow-files")
operations = manifest["operations"]["workflow-files"]
payload = b"id,name\n1,river\n"


def run(operation):
    invocation = operations[operation]
    subprocess.run(invocation["argv"], check=True, timeout=120)
    report = json.loads(Path(invocation["report_file"]).read_text())
    assert report["key"] == policy["resolved_key"]
    return report


restored = run("restore")
path = Path(restored["path"])
assert path.parent == Path.cwd()
assert restored["restore"] == {"producer": "miss", "consumer": "exact"}[role]
result = {"policy": policy, "restore": restored}
if role == "producer":
    path.mkdir(mode=0o700)
    (path / "reference.csv").write_bytes(payload)
    result["save"] = run("save")
    assert result["save"]["save"] == "created"
child = subprocess.check_output(
    [
        sys.executable,
        "-c",
        "import hashlib, os, pathlib; "
        "path = pathlib.Path(os.environ['REFERENCE_DATA']); "
        "print(path.resolve()); print(hashlib.sha256((path / 'reference.csv').read_bytes()).hexdigest())",
    ],
    env={**os.environ, policy["environment"]: str(path)},
    text=True,
    timeout=10,
)
child_path, digest = child.splitlines()
assert child_path == str(path)
assert digest == hashlib.sha256(payload).hexdigest()
result.update(child_path=child_path, checksum=digest)
print(json.dumps(result, sort_keys=True))
