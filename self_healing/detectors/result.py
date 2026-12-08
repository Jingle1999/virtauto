"""Shared Phase 9 detector result contract."""
from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class DetectorResult:
    regression: bool
    regression_id: Optional[str]
    type: Optional[str]
    severity: Optional[str]
    details: Dict[str, Any]
