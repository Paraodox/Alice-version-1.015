# core/cognitive_metadata.py

from enum import Enum
from typing import Dict, Any
import time


class ErrorAwareness(Enum):
    NONE = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3


def build_metadata(
    *,
    confidence: float = 0.5,
    self_critique: str | None = None,
    reward: float = 0.0,
    error_level: ErrorAwareness = ErrorAwareness.NONE,
    reflection_candidate: bool = False
) -> Dict[str, Any]:
    return {
        "confidence": confidence,
        "self_critique": self_critique,
        "reward": reward,
        "error_awareness": error_level.name,
        "reflection_candidate": reflection_candidate,
        "timestamp": time.time(),
    }
def analyze_metadata(responses: list) -> Dict[str, Any]:
    analysis = {
        "low_confidence_count": 0,
        "openai_usage_count": 0,
        "error_levels": {
            "NONE": 0,
            "LOW": 0,
            "MEDIUM": 0,
            "HIGH": 0
        }
    }

    for r in responses:
        if r.metadata.get("confidence", 1.0) < 0.6:
            analysis["low_confidence_count"] += 1

        if r.metadata.get("openai_used"):
            analysis["openai_usage_count"] += 1

        error_level = r.metadata.get("error_awareness", "NONE")
        if error_level in analysis["error_levels"]:
            analysis["error_levels"][error_level] += 1

    return analysis