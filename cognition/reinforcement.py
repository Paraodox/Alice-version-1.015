class ReinforcementTrainer:

    def update(self, response, personality_state):
        reward = response.confidence

        if response.metadata.get("openai_used"):
            reward -= 0.2

        personality_state["assertiveness"] = min(
            1.0,
            max(0.0, personality_state.get("assertiveness", 0.5) + reward * 0.05)
        )

        return personality_state
