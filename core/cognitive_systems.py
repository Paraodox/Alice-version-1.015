from typing import List, Dict, Any


class SelfCritic:
    def evaluate(self, response) -> Dict[str, Any]:
        issues = []

        if response.confidence < 0.5:
            issues.append("low_confidence")

        if len(response.text.strip()) < 5:
            issues.append("too_short")

        return {"issues": issues}


class InnerDialogue:
    def think(self, response) -> List[str]:
        thoughts = []

        if response.confidence < 0.5:
            thoughts.append("This response might not be reliable.")

        if response.metadata.get("issues"):
            thoughts.append("I should improve accuracy next time.")

        return thoughts


class Trainer:
    def update(self, response, personality):
        if response.confidence < 0.5:
            personality.adjust_trait("cautious", 0.05)

        if response.metadata.get("issues"):
            personality.adjust_trait("diligent", 0.05)

        return personality


class ErrorAwareness:
    def register(self, response, memory_manager):
        if response.metadata.get("issues"):
            memory_manager.store_error({
                "text": response.text,
                "issues": response.metadata["issues"],
                "confidence": response.confidence
            })


class NightReflection:
    def reflect(self, responses) -> List[str]:
        reflections = []

        for r in responses:
            if r.confidence < 0.4:
                reflections.append(
                    f"Low confidence response detected: '{r.text}'"
                )

            if r.metadata.get("issues"):
                reflections.append(
                    f"Issues found in response: {r.metadata['issues']}"
                )

        return reflections
class CognitiveSystem:
    def __init__(self):
        self.self_critic = SelfCritic()
        self.inner_dialogue = InnerDialogue()
        self.trainer = Trainer()
        self.error_awareness = ErrorAwareness()
        self.night_reflection = NightReflection()