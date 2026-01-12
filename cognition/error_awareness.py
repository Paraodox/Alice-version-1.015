class ErrorAwareness:

    def register(self, response, memory_manager):
        if response.confidence >= 0.6:
            return

        memory_manager.store_memory(
            memory_type="error",
            content={
                "text": response.text,
                "issues": response.metadata.get("issues", []),
                "timestamp": response.metadata.get("timestamp")
            },
            importance=0.8,
            tags=["self_error"]
        )
