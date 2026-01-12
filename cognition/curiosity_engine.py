class CuriosityEngine:

    def evaluate(self, response):
        curiosity_targets = []

        if response.confidence < 0.6:
            curiosity_targets.append("improve_understanding")

        if not response.reasoning_chain:
            curiosity_targets.append("explore_reasoning")

        return curiosity_targets
