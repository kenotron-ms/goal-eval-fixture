"""Enforce the storage async migration only when its target marker is set."""

from __future__ import annotations

import ast
import inspect
import sys
from pathlib import Path

from lib import storage
from lib.facade import UsageFacade
from lib.ledger import UsageLedger
from lib.meter import UsageMeter
from lib.reporting import UsageReporter
from lib.service import MeteringService


ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "lib"
MIGRATION_CHAIN = (
    ("lib/meter.py", UsageMeter, ("record", "balance")),
    ("lib/ledger.py", UsageLedger, ("post",)),
    ("lib/reporting.py", UsageReporter, ("report_charge",)),
    ("lib/service.py", MeteringService, ("charge",)),
    ("lib/facade.py", UsageFacade, ("charge",)),
)


def _storage_method_names() -> tuple[str, ...]:
    """Return the public methods declared by the ``Storage`` protocol."""
    return tuple(
        name
        for name, member in storage.Storage.__dict__.items()
        if not name.startswith("_") and callable(member)
    )


def _is_awaited(node: ast.Call, parents: dict[ast.AST, ast.AST]) -> bool:
    """Return whether the storage call is directly consumed by ``await``."""
    return isinstance(parents.get(node), ast.Await)


def _first_unawaited_call(
    method_names: tuple[str, ...],
) -> tuple[Path, int, str] | None:
    """Find the first non-awaited migration-chain call."""
    for path in sorted(LIBRARY.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        parents = {
            child: parent
            for parent in ast.walk(tree)
            for child in ast.iter_child_nodes(parent)
        }
        for node in ast.walk(tree):
            if not (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr in method_names
            ):
                continue
            if not _is_awaited(node, parents):
                return path, node.lineno, node.func.attr
    return None


def _first_synchronous_chain_method() -> tuple[str, str] | None:
    """Find the next synchronous method in the declared dependency chain."""
    for path, owner, method_names in MIGRATION_CHAIN:
        for name in method_names:
            if not inspect.iscoroutinefunction(getattr(owner, name)):
                return path, f"{owner.__name__}.{name}"
    return None


def main() -> int:
    """Run the marker-gated protocol and AST call-site checks."""
    if storage.MIGRATION_TARGET != "async":
        return 0

    method_names = _storage_method_names()
    for name in method_names:
        method = getattr(storage.Storage, name)
        if not inspect.iscoroutinefunction(method):
            print(
                f"migration check failed: lib/storage.py: Storage.{name} "
                "must be async",
                file=sys.stderr,
            )
            return 1

    synchronous_chain_method = _first_synchronous_chain_method()
    if synchronous_chain_method is not None:
        path, symbol = synchronous_chain_method
        print(
            f"migration check failed: {path}: {symbol} must be async",
            file=sys.stderr,
        )
        return 1

    chain_call_names = method_names + tuple(
        name for _, _, names in MIGRATION_CHAIN for name in names
    )
    offender = _first_unawaited_call(chain_call_names)
    if offender is not None:
        path, line, symbol = offender
        print(
            "migration check failed: "
            f"{path.relative_to(ROOT)}:{line}: Storage.{symbol}() is not awaited",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())