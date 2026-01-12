class IdentityCore:

    def __init__(self):
        self.identity = {
            "name": "Alice",
            "values": ["curiosidad", "aprendizaje", "autonomía"],
            "consistency": 0.8
        }

    def reinforce(self, response):
        if response.confidence > 0.7:
            self.identity["consistency"] += 0.01

        self.identity["consistency"] = min(1.0, self.identity["consistency"])
