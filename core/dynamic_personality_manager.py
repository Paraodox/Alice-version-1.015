
"""
Dynamic Personality Manager - Sistema de personalidades dinámicas para Alice v0.1
Extiende el sistema original con mezcla de arquetipos y evolución emocional
"""

import json
import time
import random
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path

# Importar numpy de forma segura
try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    # Crear stub básico para numpy
    class NumpyStub:
        @staticmethod
        def mean(data):
            if isinstance(data, (list, tuple)) and data:
                return sum(data) / len(data)
            return 0.0
        
        @staticmethod
        def random():
            import random
            return random.random()
        
        @staticmethod
        def clip(value, min_val, max_val):
            return max(min_val, min(max_val, value))
    
    np = NumpyStub()
    NUMPY_AVAILABLE = False

try:
    from .personality_manager import PersonalityManager, ArchetypeType, ArchetypeData
    from utils.logger import get_logger
except ImportError:
    # Fallback para importaciones directas
    from personality_manager import PersonalityManager, ArchetypeType, ArchetypeData
    import sys
    from pathlib import Path
    sys.path.append(str(Path(__file__).parent.parent))
    from utils.logger import get_logger

@dataclass
class EmotionalState:
    """Estado emocional complejo"""
    primary_emotion: str
    intensity: float  # 0.0-1.0
    secondary_emotions: Dict[str, float]
    stability: float  # Qué tan estable es el estado
    duration: float  # Cuánto tiempo ha durado
    triggers: List[str]  # Qué causó este estado

@dataclass
class PersonalityBlend:
    """Mezcla de personalidades activa"""
    primary_archetype: ArchetypeType
    secondary_archetypes: Dict[ArchetypeType, float]  # Arquetipo -> influencia (0.0-1.0)
    blend_reason: str
    confidence: float
    timestamp: float

@dataclass
class PersonalityEvolution:
    """Evolución de personalidad a lo largo del tiempo"""
    archetype: ArchetypeType
    trait_changes: Dict[str, float]  # Cambios en traits
    adaptation_score: float
    interaction_count: int
    last_evolution: float

class DynamicPersonalityManager(PersonalityManager):
    """Gestor de personalidades dinámicas que extiende el sistema base"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        
        # Estados emocionales
        self.current_emotional_state: Optional[EmotionalState] = None
        self.emotional_history: List[EmotionalState] = []
        
        # Sistema de mezcla
        self.current_blend: Optional[PersonalityBlend] = None
        self.blend_history: List[PersonalityBlend] = []
        
        # Evolución de personalidades
        self.personality_evolution: Dict[ArchetypeType, PersonalityEvolution] = {}
        
        # Configuraciones dinámicas
        self.enable_blending = config.get('enable_blending', True)
        self.enable_evolution = config.get('enable_evolution', True)
        self.emotion_decay_rate = config.get('emotion_decay_rate', 0.1)
        self.blend_threshold = config.get('blend_threshold', 0.3)
        self.evolution_threshold = config.get('evolution_threshold', 50)  # interacciones
        
        # Memoria emocional específica por personalidad
        self.personality_memories: Dict[ArchetypeType, List[Dict[str, Any]]] = {}
        
        self.logger = get_logger(__name__)
    
    async def initialize(self):
        """Inicializa el sistema de personalidades dinámicas"""
        await super().initialize()
        
        self.logger.info("Inicializando sistema de personalidades dinámicas...")
        
        try:
            # Inicializar estados emocionales
            await self._initialize_emotional_states()
            
            # Cargar evoluciones de personalidad
            await self._load_personality_evolution()
            
            # Establecer estado emocional inicial
            self.current_emotional_state = EmotionalState(
                primary_emotion="neutral",
                intensity=0.5,
                secondary_emotions={},
                stability=0.8,
                duration=0.0,
                triggers=[]
            )
            
            self.logger.info("Sistema de personalidades dinámicas inicializado")
            
        except Exception as e:
            self.logger.error(f"Error inicializando personalidades dinámicas: {e}")
            raise
    
    async def _initialize_emotional_states(self):
        """Inicializa los estados emocionales base"""
        # Cargar historial emocional si existe
        emotion_file = Path("data/emotional_history.json")
        if emotion_file.exists():
            try:
                with open(emotion_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                # Reconstruir estados emocionales
                for state_data in data.get('emotional_history', [])[-50:]:  # Últimos 50
                    state = EmotionalState(**state_data)
                    self.emotional_history.append(state)
                    
                self.logger.info(f"Cargados {len(self.emotional_history)} estados emocionales")
            except json.JSONDecodeError as e:
                self.logger.warning(f"Error cargando historial emocional (JSON corrupto): {e}")
                # Crear backup y continuar con historial vacío
                try:
                    backup_path = emotion_file.with_suffix('.json.corrupted')
                    emotion_file.rename(backup_path)
                    self.logger.info(f"Archivo corrupto respaldado como: {backup_path}")
                except Exception:
                    pass
                self.emotional_history = []
            except Exception as e:
                self.logger.warning(f"Error cargando historial emocional: {e}")
                self.emotional_history = []
    
    async def _load_personality_evolution(self):
        """Carga la evolución de personalidades"""
        evolution_file = Path("data/personality_evolution.json")
        if evolution_file.exists():
            try:
                with open(evolution_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                for archetype_str, evolution_data in data.items():
                    archetype = ArchetypeType(archetype_str)
                    evolution = PersonalityEvolution(**evolution_data)
                    self.personality_evolution[archetype] = evolution
                    
                self.logger.info(f"Cargada evolución para {len(self.personality_evolution)} arquetipos")
            except json.JSONDecodeError as e:
                self.logger.warning(f"Error cargando evolución de personalidad (JSON corrupto): {e}")
                # Crear backup y continuar con evolución vacía
                try:
                    backup_path = evolution_file.with_suffix('.json.corrupted')
                    evolution_file.rename(backup_path)
                    self.logger.info(f"Archivo corrupto respaldado como: {backup_path}")
                except Exception:
                    pass
                self.personality_evolution = {}
            except Exception as e:
                self.logger.warning(f"Error cargando evolución de personalidades: {e}")
    
    async def process_interaction(self, user_input: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Procesa una interacción considerando dinámicas emocionales"""
        
        # Analizar impacto emocional del input
        emotional_impact = await self._analyze_emotional_impact(user_input, context)
        
        # Actualizar estado emocional
        await self._update_emotional_state(emotional_impact)
        
        # Determinar si necesitamos mezcla de personalidades
        blend_needed = await self._should_blend_personalities(context)
        
        if blend_needed and self.enable_blending:
            await self._create_personality_blend(context)
        
        # Generar respuesta considerando estado actual
        response_data = await self._generate_dynamic_response(user_input, context)
        
        # Registrar interacción para evolución
        await self._record_interaction_for_evolution(user_input, context, response_data)
        
        return response_data
    
    async def _analyze_emotional_impact(self, user_input: str, context: Dict[str, Any]) -> Dict[str, float]:
        """Analiza el impacto emocional del input del usuario"""
        
        # Palabras clave emocionales
        emotion_keywords = {
            'joy': ['feliz', 'alegre', 'genial', 'excelente', 'fantástico', 'perfecto', 'increíble'],
            'anger': ['enojado', 'molesto', 'furioso', 'odio', 'terrible', 'horrible', 'estúpido'],
            'sadness': ['triste', 'deprimido', 'mal', 'horrible', 'decepcionado', 'frustrado'],
            'fear': ['miedo', 'asustado', 'nervioso', 'preocupado', 'ansioso', 'pánico'],
            'surprise': ['sorprendido', 'increíble', 'wow', 'no esperaba', 'impresionante'],
            'disgust': ['asco', 'repugnante', 'desagradable', 'horrible', 'asqueroso'],
            'love': ['amor', 'quiero', 'adoro', 'me encanta', 'amo', 'cariño'],
            'excitement': ['emocionado', 'ansioso', 'expectante', 'no puedo esperar']
        }
        
        impact = {}
        user_input_lower = user_input.lower()
        
        for emotion, keywords in emotion_keywords.items():
            score = 0.0
            for keyword in keywords:
                if keyword in user_input_lower:
                    score += 1.0
            
            # Normalizar por longitud del input
            impact[emotion] = min(1.0, score / len(user_input.split()))
        
        # Considerar contexto (sentimiento previo, personalidad activa, etc.)
        if context.get('sentiment'):
            sentiment = context['sentiment']
            if sentiment.get('polarity', 0) > 0.3:
                impact['joy'] = max(impact.get('joy', 0), 0.3)
            elif sentiment.get('polarity', 0) < -0.3:
                impact['sadness'] = max(impact.get('sadness', 0), 0.3)
        
        return impact
    
    async def _update_emotional_state(self, emotional_impact: Dict[str, float]):
        """Actualiza el estado emocional actual"""
        
        if not self.current_emotional_state:
            return
        
        # Encontrar la emoción con mayor impacto
        if emotional_impact:
            dominant_emotion = max(emotional_impact.items(), key=lambda x: x[1])
            
            if dominant_emotion[1] > 0.2:  # Umbral mínimo
                # Crear nuevo estado emocional
                new_state = EmotionalState(
                    primary_emotion=dominant_emotion[0],
                    intensity=dominant_emotion[1],
                    secondary_emotions={k: v for k, v in emotional_impact.items() 
                                      if k != dominant_emotion[0] and v > 0.1},
                    stability=0.7,  # Nuevo estado es menos estable
                    duration=0.0,
                    triggers=[f"user_input: {dominant_emotion[0]}"]
                )
                
                # Guardar estado anterior en historial
                self.emotional_history.append(self.current_emotional_state)
                self.current_emotional_state = new_state
                
                self.logger.debug(f"Estado emocional actualizado: {dominant_emotion[0]} ({dominant_emotion[1]:.2f})")
        
        # Aplicar decaimiento emocional
        await self._apply_emotional_decay()
    
    async def _apply_emotional_decay(self):
        """Aplica decaimiento natural a las emociones"""
        if not self.current_emotional_state:
            return
        
        # Reducir intensidad gradualmente
        self.current_emotional_state.intensity *= (1 - self.emotion_decay_rate)
        self.current_emotional_state.duration += 1
        
        # Aumentar estabilidad con el tiempo
        self.current_emotional_state.stability = min(1.0, 
            self.current_emotional_state.stability + 0.05)
        
        # Si la intensidad es muy baja, volver a neutral
        if self.current_emotional_state.intensity < 0.1:
            self.current_emotional_state.primary_emotion = "neutral"
            self.current_emotional_state.intensity = 0.3
            self.current_emotional_state.secondary_emotions = {}
    
    async def _should_blend_personalities(self, context: Dict[str, Any]) -> bool:
        """Determina si se necesita mezcla de personalidades"""
        
        if not self.enable_blending:
            return False
        
        # Factores que pueden requerir mezcla
        blend_factors = []
        
        # Estado emocional intenso
        if (self.current_emotional_state and 
            self.current_emotional_state.intensity > 0.7):
            blend_factors.append("high_emotional_intensity")
        
        # Situación compleja (múltiples intents)
        if context.get('intent_confidence', 1.0) < 0.6:
            blend_factors.append("ambiguous_intent")
        
        # Feedback negativo reciente
        recent_feedback = context.get('recent_feedback', [])
        if any(f.get('positive', True) == False for f in recent_feedback[-3:]):
            blend_factors.append("negative_feedback")
        
        # Personalidad actual no es efectiva
        current_effectiveness = self._calculate_personality_effectiveness()
        if current_effectiveness < 0.5:
            blend_factors.append("low_effectiveness")
        
        return len(blend_factors) >= 2
    
    def _calculate_personality_effectiveness(self) -> float:
        """Calcula la efectividad de la personalidad actual"""
        if not self.current_archetype:
            return 0.5
        
        # Usar datos de adaptación
        archetype_type = self.current_archetype.type
        if archetype_type in self.adaptation_scores:
            return self.adaptation_scores[archetype_type]
        
        return 0.5  # Valor por defecto
    
    async def _create_personality_blend(self, context: Dict[str, Any]):
        """Crea una mezcla de personalidades"""
        
        if not self.current_archetype:
            return
        
        # Determinar arquetipos secundarios apropiados
        secondary_archetypes = await self._select_secondary_archetypes(context)
        
        if secondary_archetypes:
            # Crear mezcla
            blend = PersonalityBlend(
                primary_archetype=self.current_archetype.type,
                secondary_archetypes=secondary_archetypes,
                blend_reason="context_adaptation",
                confidence=0.7,
                timestamp=time.time()
            )
            
            self.current_blend = blend
            self.blend_history.append(blend)
            
            self.logger.info(f"Mezcla de personalidad creada: {self.current_archetype.type.value} + {list(secondary_archetypes.keys())}")
    
    def get_current_archetype(self):
        """Obtiene el arquetipo actual"""
        return self.current_archetype
    
    def get_current_emotional_state(self) -> Dict[str, float]:
        """Obtiene el estado emocional actual como diccionario"""
        if not self.current_emotional_state:
            return {'neutral': 0.5}
        
        emotional_dict = {
            self.current_emotional_state.primary_emotion: self.current_emotional_state.intensity
        }
        
        # Agregar emociones secundarias
        emotional_dict.update(self.current_emotional_state.secondary_emotions)
        
        return emotional_dict
    
    async def update_from_interaction(self, user_input: str, emotional_tone: Dict[str, float], confidence: float):
        """Actualiza la personalidad basada en la interacción"""
        try:
            if not self.enable_evolution:
                return
            
            # Actualizar estado emocional
            await self._update_emotional_state(emotional_tone)
            
            # Registrar interacción para evolución
            if self.current_archetype:
                archetype_type = self.current_archetype.type
                
                if archetype_type not in self.personality_evolution:
                    self.personality_evolution[archetype_type] = PersonalityEvolution(
                        archetype=archetype_type,
                        trait_changes={},
                        adaptation_score=0.5,
                        interaction_count=0,
                        last_evolution=time.time()
                    )
                
                evolution = self.personality_evolution[archetype_type]
                evolution.interaction_count += 1
                
                # Ajustar puntuación de adaptación basada en confianza
                if confidence > 0.7:
                    evolution.adaptation_score = min(1.0, evolution.adaptation_score + 0.05)
                elif confidence < 0.4:
                    evolution.adaptation_score = max(0.0, evolution.adaptation_score - 0.03)
                
                # Evolucionar si hay suficientes interacciones
                if evolution.interaction_count >= self.evolution_threshold:
                    await self._evolve_personality(archetype_type)
                    
        except Exception as e:
            self.logger.error(f"Error actualizando desde interacción: {e}")
    
    async def _evolve_personality(self, archetype_type):
        """Evoluciona una personalidad basada en las interacciones"""
        try:
            evolution = self.personality_evolution[archetype_type]
            
            # Determinar cambios en traits basados en la adaptación
            if evolution.adaptation_score > 0.7:
                # Personalidad exitosa, reforzar traits positivos
                trait_changes = {
                    'confidence': 0.1,
                    'adaptability': 0.05,
                    'effectiveness': 0.1
                }
            elif evolution.adaptation_score < 0.3:
                # Personalidad poco exitosa, ajustar traits
                trait_changes = {
                    'flexibility': 0.1,
                    'empathy': 0.05,
                    'caution': 0.1
                }
            else:
                # Personalidad moderada, pequeños ajustes
                trait_changes = {
                    'balance': 0.05
                }
            
            evolution.trait_changes.update(trait_changes)
            evolution.last_evolution = time.time()
            evolution.interaction_count = 0  # Reset counter
            
            self.logger.info(f"Personalidad {archetype_type.value} evolucionada: {trait_changes}")
            
        except Exception as e:
            self.logger.error(f"Error evolucionando personalidad: {e}")
    
    async def _select_secondary_archetypes(self, context: Dict[str, Any]) -> Dict:
        """Selecciona arquetipos secundarios para mezcla"""
        # Implementación simplificada
        available_archetypes = [arch for arch in ArchetypeType if arch != self.current_archetype.type]
        
        # Seleccionar uno o dos arquetipos complementarios
        secondary = {}
        if available_archetypes:
            secondary[available_archetypes[0]] = 0.3
            if len(available_archetypes) > 1:
                secondary[available_archetypes[1]] = 0.2
        
        return secondary
