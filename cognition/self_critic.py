class SelfCritic:

    def evaluate(self, response):
        issues = []

        if response.confidence < 0.6:
            issues.append("low_confidence")

        if response.metadata.get("openai_used"):
            issues.append("model_dependency")

        if not response.reasoning_chain:
            issues.append("no_reasoning")

        return {
            "quality": "low" if issues else "good",
            "issues": issues
        }
