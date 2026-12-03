"""Licence guard: refuses clips from any dataset not allowed in allowed_datasets.json."""
import json
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "allowed_datasets.json"


class DatasetNotAllowed(ValueError):
    pass


def load_allowlist(path=None):
    p = Path(path) if path else DEFAULT_PATH
    return json.loads(p.read_text(encoding="utf-8"))["datasets"]


def check_dataset(dataset_id, allowlist=None):
    allowlist = allowlist if allowlist is not None else load_allowlist()
    entry = allowlist.get(dataset_id)
    if entry is None:
        raise DatasetNotAllowed(
            f"Dataset '{dataset_id}' is not in allowed_datasets.json. Add it to "
            "docs/data/DATASET_REGISTER.md first, then to the allow-list in a pull request."
        )
    if not entry.get("allowed"):
        raise DatasetNotAllowed(f"Dataset '{dataset_id}' is not allowed: {entry.get('why', 'no reason recorded')}")
    return entry
