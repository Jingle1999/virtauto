from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Any, List


REPO_ROOT = Path(__file__).resolve().parents[2]
import sys
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
from self_healing.detectors.result import DetectorResult

MANIFEST_PATH = REPO_ROOT / "self_healing/templates/artifact_manifest.json"


def load_manifest() -> List[str]:
    if MANIFEST_PATH.exists():
        data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        items = data.get("mandatory_artifacts")
        if not isinstance(items, list) or not items or not all(isinstance(x, str) and x for x in items):
            raise ValueError("invalid mandatory_artifacts manifest")
        return items
    return [
        "ops/reports/decision_trace.jsonl",
        "ops/decisions/gate_result.json",
        "ops/reports/system_status.json",
        "ops/reports/latest.json",
    ]


def detect_r3_missing_artifacts() -> DetectorResult:
    required = load_manifest()
    missing = [p for p in required if not (REPO_ROOT / p).is_file()]
    return DetectorResult(bool(missing), "R3" if missing else None,
                          "MISSING_ARTIFACT" if missing else None,
                          "blocking" if missing else None,
                          {"missing": missing, "required": required})


def detect() -> Dict[str, Any]:
    """Preserve the existing standalone JSON interface."""
    result = detect_r3_missing_artifacts()
    return {"regression": result.regression, "type": result.type or "NONE",
            "missing": result.details["missing"], "severity": result.severity or "none"}


if __name__ == "__main__":
    print(json.dumps(detect(), indent=2, sort_keys=True))
