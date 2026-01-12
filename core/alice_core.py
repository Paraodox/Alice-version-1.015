"""
Alice Core - Núcleo principal del asistente virtual
Arquitectura simplificada, extensible y cognitiva
"""

import asyncio
import time
import json
from typing import Dict, Any, List
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from collections import Counter

from utils.logger import get_logger

# =========================
# ESTADOS
# =========================

class AliceState(Enum):
    IDLE = "idle"
    PROCESSING = "processing"
    ERROR = "error"


# =========================
# ESTRUCTURAS
# =========================

@dataclass
class AliceCommand:
    text: str
    timestamp: float
    source: str
    context: Dict[str, Any]


@dataclass
class GeneratedResponse:
    text: str
    confidence: float = 0.7
    response_type: str = "normal"

    emotional_tone: Dict[str, float] = field(default_factory=dict)
    actions_required: List[str] = field(default_factory=list)
    reasoning_chain: List[str] = field(default_factory=list)

    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)


# =========================
# NÚCLEO
# =========================

class AliceCore:

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = get_logger(__name__)

        self.state = AliceState.IDLE
        self.command_history: List[AliceCommand] = []
        self.today_responses: List[GeneratedResponse] = []

        self.max_history = config.get("max_history", 1000)

        self.running = False

    # =========================
    # INICIALIZACIÓN
    # =========================

    async def initialize(self):
        """Inicializa todos los sistemas de Alice"""
        try:
            self.logger.info("Inicializando sistemas de Alice...")
            self.running = True
            self.logger.info("Alice inicializada correctamente")
            return True
        except Exception as e:
            self.logger.error(f"Error durante inicialización: {e}")
            return False

    # =========================
    # CICLO PRINCIPAL
    # =========================

    async def process_cycle(self):
        """Procesa un ciclo de la máquina de estados de Alice"""
        if self.state == AliceState.IDLE:
            # En idle, no hacer nada
            pass
        elif self.state == AliceState.PROCESSING:
            # Esperar a que termine el procesamiento
            pass
        elif self.state == AliceState.ERROR:
            # Log del error
            self.logger.warning("Alice en estado ERROR")
            self.state = AliceState.IDLE
        
        # Limpiar historial si es necesario
        self.cleanup_history()

    async def process_command(self, text: str, source: str = "text") -> Dict[str, Any]:
        self.state = AliceState.PROCESSING

        command = AliceCommand(
            text=text,
            timestamp=time.time(),
            source=source,
            context={}
        )

        try:
            # 1️⃣ Generar respuesta base (placeholder)
            response = self._generate_base_response(text)

            # 2️⃣ Cognición
            self._apply_self_critique(response)
            self._apply_inner_dialogue(response)
            self._apply_error_awareness(response)
            self._apply_reinforcement(response)

            # 3️⃣ Guardar
            self.command_history.append(command)
            self.today_responses.append(response)

            self.state = AliceState.IDLE

            return {
                "success": True,
                "text": response.text,
                "confidence": response.confidence,
                "metadata": response.metadata
            }

        except Exception as e:
            self.state = AliceState.ERROR
            self.logger.error(f"Error: {e}")

            return {
                "success": False,
                "text": "Ocurrió un error procesando el comando.",
                "confidence": 0.1
            }

    # =========================
    # RESPUESTA BASE (SIMPLIFICADA)
    # =========================

    def _generate_base_response(self, text: str) -> GeneratedResponse:
        return GeneratedResponse(
            text=f"Procesé tu mensaje: {text}",
            confidence=0.75,
            emotional_tone={"neutral": 1.0},
            reasoning_chain=["Base response generated"]
        )

    # =========================
    # COGNICIÓN (FUNCIONES SIMPLES)
    # =========================

    def _apply_self_critique(self, response: GeneratedResponse):
        issues = []

        if response.confidence < 0.5:
            issues.append("low_confidence")

        if len(response.text.strip()) < 10:
            issues.append("too_short")

        response.metadata["issues"] = issues

    def _apply_inner_dialogue(self, response: GeneratedResponse):
        thoughts = []

        if response.metadata.get("issues"):
            thoughts.append("This response could be improved.")

        if response.confidence < 0.5:
            thoughts.append("I am not fully sure about this answer.")

        response.metadata["inner_thoughts"] = thoughts

    def _apply_error_awareness(self, response: GeneratedResponse):
        error_level = "none"

        if response.metadata.get("issues"):
            error_level = "low"

        if response.confidence < 0.4:
            error_level = "high"

        response.metadata["error_level"] = error_level

    def _apply_reinforcement(self, response: GeneratedResponse):
        reward = 0.0

        if response.confidence > 0.7:
            reward += 0.2

        if not response.metadata.get("issues"):
            reward += 0.3

        response.metadata["reward"] = reward

    # =========================
    # REFLEXIÓN NOCTURNA
    # =========================

    async def run_night_reflection(self):
        if not self.today_responses:
            return

        reflections = []

        for r in self.today_responses:
            if r.confidence < 0.4:
                reflections.append(
                    f"Low confidence response: '{r.text}'"
                )

            if r.metadata.get("issues"):
                reflections.append(
                    f"Issues detected: {r.metadata['issues']}"
                )

        self.logger.info("[NightReflection]")
        for r in reflections:
            self.logger.info(r)

        self._store_reflection(reflections)
        self.today_responses.clear()

    # =========================
    # PERSISTENCIA SIMPLE
    # =========================

    def _store_reflection(self, reflections: List[str]):
        Path("data").mkdir(exist_ok=True)
        path = Path("data/night_reflection.json")

        data = []
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))

        data.append({
            "timestamp": time.time(),
            "reflections": reflections
        })

        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    # =========================
    # LIMPIEZA
    # =========================

    async def shutdown(self):
        """Cierra Alice de forma limpia"""
        self.running = False
        self.logger.info("Apagando Alice...")
        await self.run_night_reflection()
        self.logger.info("Alice apagado correctamente")

    def cleanup_history(self):
        if len(self.command_history) > self.max_history:
            self.command_history = self.command_history[-self.max_history // 2:]
