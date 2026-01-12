import time
from typing import Dict, Any, Optional, List

from core.generated_response import GeneratedResponse, ResponseType
from core.response_context import ResponseContext


class ResponseGenerator:

    def __init__(self, reasoning_engine=None):
        """
        reasoning_engine:
        - Puede ser None
        - Puede ser tu motor local
        - Puede ser OpenAI
        """
        self.reasoning_engine = reasoning_engine

    # ==========================================================
    # 🔹 MÉTODO PRINCIPAL
    # ==========================================================
    def generate_response(
        self,
        context: ResponseContext,
        memory_context: List[Dict[str, Any]]
    ) -> GeneratedResponse:

        reasoning_output = None
        openai_used = False

        # ---------- RAZONAMIENTO ----------
        if self.reasoning_engine:
            try:
                reasoning_output = self.reasoning_engine.reason(
                    user_input=context.user_input,
                    memory=memory_context,
                    personality=context.current_personality,
                    emotional_state=context.alice_emotional_state
                )
                openai_used = True
            except Exception:
                reasoning_output = None

        # ---------- TEXTO FINAL ----------
        final_text = self._compose_text(context, reasoning_output)

        # ---------- COMPONENTES ----------
        follow_ups = self._generate_follow_ups(context)
        actions = self._detect_actions(context)
        memory_updates = self._build_memory_updates(context, reasoning_output)

        # ---------- CONFIANZA ----------
        confidence = self._calculate_confidence(
            context=context,
            reasoning_output=reasoning_output,
            memory_context=memory_context
        )

        # ---------- RESPONSE TYPE ----------
        response_type = ResponseType.NORMAL

        # ---------- RESPUESTA FINAL ----------
        return GeneratedResponse(
            text=final_text,
            response_type=response_type,
            confidence=confidence,

            emotional_tone=context.alice_emotional_state,
            personality_influence=context.current_personality,

            follow_up_suggestions=follow_ups,
            actions_required=actions,
            memory_updates=memory_updates,

            reasoning_chain=(
                reasoning_output.get("reasoning_chain", [])
                if reasoning_output else []
            ),

            metadata={
                "openai_used": openai_used,
                "has_reasoning": reasoning_output is not None,
                "timestamp": time.time()
            }
        )

    # ==========================================================
    # 🔹 SUBSISTEMAS
    # ==========================================================

    def _compose_text(
        self,
        context: ResponseContext,
        reasoning_output: Optional[Dict[str, Any]]
    ) -> str:

        if reasoning_output and "final_answer" in reasoning_output:
            return reasoning_output["final_answer"]

        # Fallback simple pero vivo
        personality = context.current_personality.lower()

        if personality == "deredere":
            return "Hola~ 💕 Estoy aquí contigo. ¿En qué te ayudo?"
        elif personality == "tsundere":
            return "N-no es que quiera ayudarte o algo así… ¿qué necesitas?"
        else:
            return "Estoy lista para ayudarte. Dime."

    def _generate_follow_ups(self, context: ResponseContext) -> List[str]:
        return [
            "¿Quieres que profundice?",
            "¿Te ayudo con otra cosa?",
            "¿Deseas que lo recuerde?"
        ]

    def _detect_actions(self, context: ResponseContext) -> List[str]:
        # Placeholder para acciones del sistema
        return []

    def _build_memory_updates(
        self,
        context: ResponseContext,
        reasoning_output: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:

        updates = []

        if reasoning_output:
            updates.append({
                "type": "episodic",
                "content": {
                    "user_input": context.user_input,
                    "summary": reasoning_output.get("summary", ""),
                }
            })

        return updates

    def _calculate_confidence(
        self,
        context: ResponseContext,
        reasoning_output: Optional[Dict[str, Any]],
        memory_context: List[Dict[str, Any]]
    ) -> float:

        confidence = 0.5

        if reasoning_output:
            confidence += 0.2

        if memory_context:
            confidence += 0.1

        if context.current_personality:
            confidence += 0.1

        return min(confidence, 1.0)
