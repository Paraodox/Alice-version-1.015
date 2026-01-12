
"""
NLP Processor - Procesamiento de lenguaje natural para Alice
Maneja el análisis y comprensión de comandos de texto y voz
Integrado con sistema de personalidades múltiples
"""

import re
import json
import time
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from utils.logger import get_logger

class IntentType(Enum):
    """Tipos de intents que Alice puede reconocer"""
    COMPUTER_CONTROL = "computer_control"
    MULTIMEDIA_ANALYSIS = "multimedia_analysis"
    GAME_ASSISTANCE = "game_assistance"
    SYSTEM_COMMAND = "system_command"
    CONVERSATION = "conversation"
    PERSONALITY_COMMAND = "personality_command"  # Nuevo tipo para comandos de personalidad
    UNKNOWN = "unknown"

@dataclass
class Intent:
    """Estructura para intents procesados"""
    type: IntentType
    action: str
    entities: Dict[str, Any]
    confidence: float
    raw_text: str

class NLPProcessor:
    """Procesador de lenguaje natural para Alice"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = get_logger(__name__)
        
        # Patrones de comandos
        self.command_patterns = {}
        self.entity_extractors = {}
        
        # Configuraciones
        self.language = config.get('language', 'es')
        self.confidence_threshold = config.get('confidence_threshold', 0.7)
        
        # Modelos NLP (se cargarán en initialize)
        self.nlp_model = None
        self.intent_classifier = None
        
        # Referencia al sistema de personalidades
        self.personality_manager = None
        
        # Estado
        self.initialized = False
    
    def set_personality_manager(self, personality_manager):
        """Establece la referencia al gestor de personalidades"""
        self.personality_manager = personality_manager
    
    async def initialize(self):
        """Inicializa el procesador NLP"""
        self.logger.info("Inicializando procesador NLP...")
        
        try:
            # Cargar patrones de comandos (ahora incluye personalidad)
            await self._load_command_patterns()
            
            # Inicializar extractores de entidades
            await self._initialize_entity_extractors()
            
            # Cargar modelos NLP si están disponibles
            await self._load_nlp_models()
            
            self.initialized = True
            self.logger.info("Procesador NLP inicializado correctamente")
            
        except Exception as e:
            self.logger.error(f"Error inicializando NLP: {e}")
            raise
    
    async def process_command(self, text: str) -> Dict[str, Any]:
        """Procesa un comando de texto y extrae el intent"""
        if not self.initialized:
            await self.initialize()
            
        self.logger.debug(f"Procesando comando: {text}")
        
        try:
            # Limpiar y normalizar texto
            normalized_text = self._normalize_text(text)
            
            # Clasificar intent
            intent = await self._classify_intent(normalized_text)
            
            # Extraer entidades
            entities = await self._extract_entities(normalized_text, intent.type)
            
            # Aplicar contexto de personalidad si está disponible
            personality_context = await self._get_personality_context()
            
            # Crear resultado
            result = {
                'type': intent.type.value,
                'action': intent.action,
                'entities': entities,
                'confidence': intent.confidence,
                'raw_text': text,
                'normalized_text': normalized_text,
                'personality_context': personality_context,
                'timestamp': time.time()
            }
            
            self.logger.debug(f"Intent procesado: {result}")
            return result
            
        except Exception as e:
            self.logger.error(f"Error procesando comando: {e}")
            return {
                'type': IntentType.UNKNOWN.value,
                'action': 'unknown',
                'entities': {},
                'confidence': 0.0,
                'raw_text': text,
                'error': str(e),
                'timestamp': time.time()
            }
    
    async def _get_personality_context(self) -> Dict[str, Any]:
        """Obtiene contexto de personalidad para el procesamiento"""
        if not self.personality_manager:
            return {}
        
        try:
            current_archetype = self.personality_manager.get_current_archetype()
            if current_archetype:
                return {
                    'archetype_name': current_archetype.name,
                    'archetype_type': current_archetype.type.value,
                    'communication_style': current_archetype.communication_style,
                    'preferred_expressions': current_archetype.preferred_expressions
                }
        except Exception as e:
            self.logger.error(f"Error obteniendo contexto de personalidad: {e}")
        
        return {}
    
    def _normalize_text(self, text: str) -> str:
        """Normaliza el texto de entrada"""
        # Convertir a minúsculas
        text = text.lower().strip()
        
        # Remover caracteres especiales innecesarios pero mantener algunos
        text = re.sub(r'[^\w\s\-_.,!?]', '', text)
        
        # Normalizar espacios
        text = re.sub(r'\s+', ' ', text)
        
        # Normalizar algunas palabras comunes
        replacements = {
            'hacer click': 'clic',
            'hacer clic': 'clic',
            'clickear': 'clic',
            'presionar': 'clic',
            'tocar': 'clic'
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text
    
    async def _classify_intent(self, text: str) -> Intent:
        """Clasifica el intent del texto"""
        best_match = None
        best_confidence = 0.0
        
        # Buscar en patrones de comandos
        for intent_type, patterns in self.command_patterns.items():
            for pattern_data in patterns:
                confidence = self._match_pattern(text, pattern_data)
                if confidence > best_confidence:
                    best_confidence = confidence
                    best_match = {
                        'type': IntentType(intent_type),
                        'action': pattern_data.get('action', 'unknown'),
                        'confidence': confidence
                    }
        
        # Si no hay match suficiente, clasificar como desconocido
        if best_confidence < self.confidence_threshold:
            return Intent(
                type=IntentType.UNKNOWN,
                action='unknown',
                entities={},
                confidence=best_confidence,
                raw_text=text
            )
        
        return Intent(
            type=best_match['type'],
            action=best_match['action'],
            entities={},
            confidence=best_match['confidence'],
            raw_text=text
        )
    
    def _match_pattern(self, text: str, pattern_data: Dict[str, Any]) -> float:
        """Calcula la confianza de match con un patrón"""
        pattern = pattern_data.get('pattern', '')
        keywords = pattern_data.get('keywords', [])
        
        confidence = 0.0
        
        # Match por expresión regular si existe
        if pattern:
            try:
                if re.search(pattern, text, re.IGNORECASE):
                    confidence += 0.8
            except re.error:
                self.logger.warning(f"Patrón regex inválido: {pattern}")
        
        # Match por palabras clave
        if keywords:
            matched_keywords = sum(1 for keyword in keywords if keyword.lower() in text)
            if keywords:
                keyword_confidence = matched_keywords / len(keywords)
                confidence += keyword_confidence * 0.6
        
        return min(confidence, 1.0)
    
    async def _extract_entities(self, text: str, intent_type: IntentType) -> Dict[str, Any]:
        """Extrae entidades del texto según el tipo de intent"""
        entities = {}
        
        try:
            if intent_type == IntentType.COMPUTER_CONTROL:
                entities.update(await self._extract_computer_entities(text))
            elif intent_type == IntentType.MULTIMEDIA_ANALYSIS:
                entities.update(await self._extract_multimedia_entities(text))
            elif intent_type == IntentType.GAME_ASSISTANCE:
                entities.update(await self._extract_game_entities(text))
            elif intent_type == IntentType.SYSTEM_COMMAND:
                entities.update(await self._extract_system_entities(text))
            elif intent_type == IntentType.PERSONALITY_COMMAND:
                entities.update(await self._extract_personality_entities(text))
                
        except Exception as e:
            self.logger.error(f"Error extrayendo entidades: {e}")
        
        return entities
    
    async def _extract_personality_entities(self, text: str) -> Dict[str, Any]:
        """Extrae entidades relacionadas con comandos de personalidad"""
        entities = {}
        
        # Extraer nombres de arquetipos
        archetype_patterns = [
            r'cambiar\s+(?:personalidad\s+)?(?:a\s+)?(\w+)',
            r'usar\s+personalidad\s+(\w+)',
            r'activar\s+(\w+)',
            r'modo\s+(\w+)'
        ]
        
        for pattern in archetype_patterns:
            match = re.search(pattern, text)
            if match:
                entities['archetype_name'] = match.group(1)
                break
        
        # Extraer comandos de configuración de personalidad
        config_patterns = [
            r'configurar\s+personalidad',
            r'ajustar\s+comportamiento',
            r'modificar\s+personalidad'
        ]
        
        for pattern in config_patterns:
            if re.search(pattern, text):
                entities['config_type'] = 'personality_settings'
                break
        
        return entities
    
    async def _extract_computer_entities(self, text: str) -> Dict[str, Any]:
        """Extrae entidades relacionadas con control de computadora"""
        entities = {}
        
        # Extraer coordenadas
        coord_patterns = [
            r'(\d+)[,\s]+(\d+)',
            r'posicion\s+(\d+)\s+(\d+)',
            r'coordenadas?\s+(\d+)[,\s]+(\d+)'
        ]
        
        for pattern in coord_patterns:
            coord_match = re.search(pattern, text)
            if coord_match:
                entities['coordinates'] = [int(coord_match.group(1)), int(coord_match.group(2))]
                break
        
        # Extraer nombres de aplicaciones
        app_patterns = [
            r'abrir\s+(\w+)',
            r'cerrar\s+(\w+)',
            r'cambiar\s+a\s+(\w+)',
            r'ejecutar\s+(\w+)'
        ]
        for pattern in app_patterns:
            match = re.search(pattern, text)
            if match:
                entities['application'] = match.group(1)
                break
        
        # Extraer texto a escribir
        text_patterns = [
            r'escribir\s+"([^"]+)"',
            r'teclear\s+"([^"]+)"',
            r'escribir\s+(.+)',
            r'teclear\s+(.+)'
        ]
        for pattern in text_patterns:
            text_match = re.search(pattern, text)
            if text_match:
                entities['text_to_type'] = text_match.group(1).strip('"')
                break
        
        # Extraer teclas especiales
        key_patterns = [
            r'presionar\s+(enter|escape|tab|space|ctrl|alt|shift)',
            r'tecla\s+(enter|escape|tab|space|ctrl|alt|shift)'
        ]
        for pattern in key_patterns:
            key_match = re.search(pattern, text)
            if key_match:
                entities['key'] = key_match.group(1)
                break
        
        return entities
    
    async def _extract_multimedia_entities(self, text: str) -> Dict[str, Any]:
        """Extrae entidades relacionadas con análisis multimedia"""
        entities = {}
        
        # Extraer URLs de YouTube
        youtube_patterns = [
            r'(?:youtube\.com/watch\?v=|youtu\.be/)([a-zA-Z0-9_-]+)',
            r'video\s+([a-zA-Z0-9_-]+)',
            r'youtube\s+([a-zA-Z0-9_-]+)'
        ]
        
        for pattern in youtube_patterns:
            youtube_match = re.search(pattern, text)
            if youtube_match:
                entities['youtube_id'] = youtube_match.group(1)
                break
        
        # Extraer tipos de análisis
        analysis_types = ['transcribir', 'resumir', 'analizar', 'extraer', 'descargar']
        for analysis_type in analysis_types:
            if analysis_type in text:
                entities['analysis_type'] = analysis_type
                break
        
        # Extraer rutas de archivos
        file_patterns = [
            r'archivo\s+"([^"]+)"',
            r'video\s+"([^"]+)"',
            r'audio\s+"([^"]+)"'
        ]
        for pattern in file_patterns:
            file_match = re.search(pattern, text)
            if file_match:
                entities['file_path'] = file_match.group(1)
                break
        
        return entities
    
    async def _extract_game_entities(self, text: str) -> Dict[str, Any]:
        """Extrae entidades relacionadas con asistencia en juegos"""
        entities = {}
        
        # Extraer nombres de juegos
        game_patterns = [
            r'juego\s+(\w+)',
            r'jugando\s+(\w+)',
            r'en\s+(\w+)'
        ]
        for pattern in game_patterns:
            game_match = re.search(pattern, text)
            if game_match:
                entities['game_name'] = game_match.group(1)
                break
        
        # Extraer tipos de asistencia
        assistance_types = ['ayuda', 'estrategia', 'analizar', 'observar', 'monitorear']
        for assistance_type in assistance_types:
            if assistance_type in text:
                entities['assistance_type'] = assistance_type
                break
        
        # Extraer regiones de pantalla
        region_patterns = [
            r'region\s+(\w+)',
            r'area\s+(\w+)',
            r'zona\s+(\w+)'
        ]
        for pattern in region_patterns:
            region_match = re.search(pattern, text)
            if region_match:
                entities['screen_region'] = region_match.group(1)
                break
        
        return entities
    
    async def _extract_system_entities(self, text: str) -> Dict[str, Any]:
        """Extrae entidades relacionadas con comandos del sistema"""
        entities = {}
        
        # Extraer comandos del sistema
        system_commands = ['estado', 'configuracion', 'ayuda', 'reiniciar', 'cerrar', 'version']
        for command in system_commands:
            if command in text:
                entities['system_command'] = command
                break
        
        # Extraer parámetros de configuración
        config_patterns = [
            r'configurar\s+(\w+)',
            r'cambiar\s+(\w+)',
            r'ajustar\s+(\w+)'
        ]
        for pattern in config_patterns:
            config_match = re.search(pattern, text)
            if config_match:
                entities['config_parameter'] = config_match.group(1)
                break
        
        return entities
    
    async def _load_command_patterns(self):
        """Carga los patrones de comandos desde configuración"""
        # Patrones básicos por defecto (ahora incluye personalidad)
        self.command_patterns = {
            'computer_control': [
                {
                    'pattern': r'(hacer\s+)?clic\s+(en\s+)?(\d+)[,\s]+(\d+)',
                    'keywords': ['clic', 'click', 'presionar'],
                    'action': 'click'
                },
                {
                    'pattern': r'escribir\s+.+',
                    'keywords': ['escribir', 'teclear', 'tipear'],
                    'action': 'type'
                },
                {
                    'pattern': r'abrir\s+\w+',
                    'keywords': ['abrir', 'ejecutar', 'lanzar'],
                    'action': 'open_application'
                },
                {
                    'pattern': r'cerrar\s+\w+',
                    'keywords': ['cerrar', 'terminar'],
                    'action': 'close_application'
                },
                {
                    'pattern': r'captura|screenshot|pantalla',
                    'keywords': ['captura', 'screenshot', 'pantalla'],
                    'action': 'screenshot'
                },
                {
                    'pattern': r'presionar\s+(enter|escape|tab|space)',
                    'keywords': ['presionar', 'tecla'],
                    'action': 'key_press'
                }
            ],
            'multimedia_analysis': [
                {
                    'pattern': r'analizar\s+(video|audio)',
                    'keywords': ['analizar', 'transcribir', 'resumir'],
                    'action': 'analyze_media'
                },
                {
                    'pattern': r'descargar\s+video',
                    'keywords': ['descargar', 'youtube'],
                    'action': 'download_video'
                },
                {
                    'pattern': r'transcribir',
                    'keywords': ['transcribir', 'texto'],
                    'action': 'transcribe'
                }
            ],
            'game_assistance': [
                {
                    'pattern': r'ayuda\s+(con\s+)?juego',
                    'keywords': ['ayuda', 'juego', 'asistir'],
                    'action': 'assist_game'
                },
                {
                    'pattern': r'observar\s+pantalla',
                    'keywords': ['observar', 'analizar', 'pantalla', 'monitorear'],
                    'action': 'observe_screen'
                },
                {
                    'pattern': r'modo\s+juego',
                    'keywords': ['modo', 'juego'],
                    'action': 'game_mode'
                }
            ],
            'system_command': [
                {
                    'pattern': r'(como\s+estas|estado)',
                    'keywords': ['estado', 'como estas', 'status'],
                    'action': 'get_status'
                },
                {
                    'pattern': r'ayuda|help',
                    'keywords': ['ayuda', 'help'],
                    'action': 'show_help'
                },
                {
                    'pattern': r'configuracion|config',
                    'keywords': ['configuracion', 'config', 'ajustes'],
                    'action': 'show_config'
                },
                {
                    'pattern': r'version',
                    'keywords': ['version'],
                    'action': 'show_version'
                }
            ],
            'personality_command': [  # Nuevos patrones para personalidad
                {
                    'pattern': r'cambiar\s+personalidad\s+(a\s+)?(\w+)',
                    'keywords': ['cambiar', 'personalidad'],
                    'action': 'change_archetype'
                },
                {
                    'pattern': r'usar\s+personalidad\s+(\w+)',
                    'keywords': ['usar', 'personalidad'],
                    'action': 'change_archetype'
                },
                {
                    'pattern': r'activar\s+(\w+)',
                    'keywords': ['activar', 'modo'],
                    'action': 'change_archetype'
                },
                {
                    'pattern': r'mostrar\s+arquetipos|listar\s+personalidades',
                    'keywords': ['mostrar', 'arquetipos', 'personalidades'],
                    'action': 'list_archetypes'
                },
                {
                    'pattern': r'estadisticas\s+personalidad',
                    'keywords': ['estadisticas', 'personalidad'],
                    'action': 'personality_stats'
                },
                {
                    'pattern': r'configurar\s+personalidad',
                    'keywords': ['configurar', 'personalidad'],
                    'action': 'configure_personality'
                }
            ],
            'conversation': [
                {
                    'pattern': r'hola|hi|hello',
                    'keywords': ['hola', 'hi', 'hello', 'saludos'],
                    'action': 'greet'
                },
                {
                    'pattern': r'gracias|thanks',
                    'keywords': ['gracias', 'thanks'],
                    'action': 'thank'
                },
                {
                    'pattern': r'adios|bye|hasta\s+luego',
                    'keywords': ['adios', 'bye', 'hasta luego'],
                    'action': 'farewell'
                },
                {
                    'pattern': r'como\s+estas|que\s+tal',
                    'keywords': ['como estas', 'que tal'],
                    'action': 'how_are_you'
                }
            ]
        }
    
    async def _initialize_entity_extractors(self):
        """Inicializa los extractores de entidades"""
        # Configurar extractores básicos (ahora incluye personalidad)
        self.entity_extractors = {
            'numbers': r'\d+',
            'coordinates': r'(\d+)[,\s]+(\d+)',
            'applications': r'(chrome|firefox|notepad|calculator|explorer)',
            'files': r'"([^"]+\.(txt|doc|pdf|mp4|mp3|avi))"',
            'archetypes': r'(tsundere|yandere|kuudere|dandere|genki|onee|ojousama|imouto|sensei|deredere|gyaru|kamidere)'
        }
    
    async def _load_nlp_models(self):
        """Carga modelos NLP avanzados si están disponibles"""
        try:
            # TODO: Cargar modelos de spaCy o transformers si están disponibles
            # import spacy
            # self.nlp_model = spacy.load("es_core_news_sm")
            self.logger.info("Modelos NLP básicos cargados")
        except Exception as e:
            self.logger.warning(f"No se pudieron cargar modelos NLP avanzados: {e}")
    
    def get_supported_commands(self) -> Dict[str, List[str]]:
        """Retorna lista de comandos soportados por categoría"""
        commands = {}
        for intent_type, patterns in self.command_patterns.items():
            commands[intent_type] = []
            for pattern_data in patterns:
                action = pattern_data.get('action', 'unknown')
                keywords = pattern_data.get('keywords', [])
                commands[intent_type].append({
                    'action': action,
                    'keywords': keywords
                })
        return commands
    
    async def shutdown(self):
        """Cierra el procesador NLP"""
        self.logger.info("Cerrando procesador NLP...")
        # Limpiar recursos si es necesario
        self.initialized = False
        self.logger.info("Procesador NLP cerrado")
