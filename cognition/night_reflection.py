class NightReflectionEngine:

    def reflect(self, responses):
        summary = {
            "low_confidence": 0,
            "openai_usage": 0,
            "issues": {}
        }

        for r in responses:
            if r.confidence < 0.6:
                summary["low_confidence"] += 1

            if r.metadata.get("openai_used"):
                summary["openai_usage"] += 1

            for issue in r.metadata.get("issues", []):
                summary["issues"][issue] = summary["issues"].get(issue, 0) + 1

        return summary
