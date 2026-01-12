class InnerDialogue:

    def think(self, response):
        thoughts = []

        if response.confidence < 0.6:
            thoughts.append("No estoy satisfecha con esta respuesta.")

        if response.metadata.get("openai_used"):
            thoughts.append("Dependí demasiado de ayuda externa.")

        return thoughts
