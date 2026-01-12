
"""
NLP Engine - Motor de procesamiento de lenguaje natural mejorado para Alice v0.1
Integra spaCy, análisis de sentimientos y comprensión contextual avanzada
"""

import spacy
import re
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from textblob import TextBlob
from collections import Counter
import numpy as np

try:
    from utils.logger import get_logger
except ImportError:
    import sys
    from pathlib import Path
    sys.path.append(str(Path(__file__).parent.parent))
    from utils.logger import get_logger

@dataclass
class NLPResult:
    """Resultado del análisis NLP"""
    text: str
    tokens: List[str]
    entities: List[Dict[str, Any]]
    sentiment: Dict[str, float]
    intent: str
    confidence: float
    keywords: List[str]
    context_embeddings: Optional[np.ndarray]
    linguistic_features: Dict[str, Any]

@dataclass
class SentimentAnalysis:
    """Análisis de sentimientos detallado"""
    polarity: float  # -1.0 (negativo) a 1.0 (positivo)
    subjectivity: float  # 0.0 (objetivo) a 1.0 (subjetivo)
    emotion_scores: Dict[str, float]  # joy, anger, fear, sadness, surprise, disgust
    intensity: float  # 0.0 a 1.0

class NLPEngine:
    """Motor de procesamiento de lenguaje natural avanzado"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = get_logger(__name__)
        
        # Modelos NLP
        self.nlp = None
        self.sentiment_analyzer = None
        
        # Patrones de intención
        self.intent_patterns = {
            'computer_control': [
                r'(abrir|cerrar|ejecutar|lanzar|iniciar)\s+(.+)',
                r'(hacer\s+clic|clickear|presionar)\s+(.+)',
                r'(escribir|teclear|tipear)\s+(.+)',
                r'(captura|screenshot|pantalla)',
                r'(ventana|aplicación|programa)\s+(.+)'
            ],
            'multimedia_analysis': [
                r'(descargar|bajar)\s+(video|audio|música)\s+(.+)',
                r'(analizar|revisar|examinar)\s+(imagen|video|audio)\s+(.+)',
                r'(transcribir|convertir)\s+(.+)',
                r'(reproducir|play|pausar|stop)\s+(.+)'
            ],
            'game_assistance': [
                r'(ayuda|asistencia)\s+(juego|game)\s+(.+)',
                r'(estrategia|táctica|consejo)\s+(.+)',
                r'(nivel|stage|fase)\s+(.+)',
                r'(puntuación|score|estadísticas)\s+(.+)'
            ],
            'system_command': [
                r'(estado|status|información)\s+(sistema|alice)',
                r'(configurar|ajustar|cambiar)\s+(.+)',
                r'(reiniciar|resetear|limpiar)\s+(.+)',
                r'(guardar|cargar|exportar|importar)\s+(.+)'
            ],
            'personality_command': [
                r'(cambiar|cambiate|ser|actuar)\s+(personalidad|arquetipo)\s+(.+)',
                r'(mostrar|listar|ver)\s+(personalidades|arquetipos)',
                r'(estadísticas|stats)\s+(personalidad|arquetipo)',
                r'(comportarte|actúa)\s+como\s+(.+)'
            ],
            'conversation': [
                r'(hola|hi|hey|buenas|saludos)',
                r'(gracias|thank you|thx)',
                r'(adiós|bye|hasta luego|nos vemos)',
                r'(cómo\s+estás|how\s+are\s+you)',
                r'(qué\s+tal|what\'s\s+up)'
            ],
            'question': [
                r'^(qué|what|cuál|which|cómo|how|cuándo|when|dónde|where|por\s+qué|why)',
                r'(puedes|can\s+you|podrías|could\s+you)\s+(.+)',
                r'(sabes|do\s+you\s+know|conoces)\s+(.+)'
            ],
            'memory_query': [
                r'(recuerdas|remember|recordar)\s+(.+)',
                r'(qué\s+pasó|what\s+happened)\s+(.+)',
                r'(cuándo|when)\s+(fue|was|ocurrió|happened)\s+(.+)',
                r'(historial|history|registro)\s+(.+)'
            ]
        }
        
        # Palabras clave emocionales
        self.emotion_keywords = {
            'joy': ['feliz', 'alegre', 'contento', 'genial', 'excelente', 'fantástico', 'happy', 'great'],
            'anger': ['enojado', 'molesto', 'furioso', 'irritado', 'angry', 'mad', 'frustrated'],
            'fear': ['miedo', 'asustado', 'nervioso', 'preocupado', 'afraid', 'scared', 'worried'],
            'sadness': ['triste', 'deprimido', 'melancólico', 'sad', 'depressed', 'down'],
            'surprise': ['sorprendido', 'asombrado', 'impresionado', 'surprised', 'amazed', 'wow'],
            'disgust': ['asco', 'repugnante', 'desagradable', 'disgusting', 'gross', 'yuck']
        }
        
        # Estado
        self.initialized = False
    
    async def initialize(self):
        """Inicializa el motor NLP"""
        self.logger.info("Inicializando motor NLP avanzado...")
        
        try:
            # Cargar modelo de spaCy
            self.logger.info("Cargando modelo spaCy...")
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                self.logger.warning("Modelo spaCy no encontrado, usando modelo básico")
                self.nlp = spacy.blank("en")
                # Añadir componentes básicos necesarios
                self.nlp.add_pipe('sentencizer')
            
            # Inicializar analizador de sentimientos
            self.sentiment_analyzer = TextBlob
            
            self.initialized = True
            self.logger.info("Motor NLP inicializado correctamente")
            
        except Exception as e:
            self.logger.error(f"Error inicializando motor NLP: {e}")
            raise
    
    async def analyze_text(self, text: str, context: Optional[Dict[str, Any]] = None) -> NLPResult:
        """Análisis completo de texto"""
        if not self.initialized:
            await self.initialize()
        
        # Preprocesar texto
        cleaned_text = self._preprocess_text(text)
        
        # Análisis con spaCy (self.nlp ya no será None después de initialize)
        doc = self.nlp(cleaned_text) if self.nlp else None
        if doc is None:
            # Fallback si spaCy no está disponible
            if self.nlp:
                doc = self.nlp.blank("en")(cleaned_text)
            else:
                # Crear un documento vacío
                raise RuntimeError("NLP engine no inicializado correctamente")
        
        # Extraer tokens
        tokens = [token.text.lower() for token in doc if not token.is_stop and not token.is_punct]
        
        # Extraer entidades
        entities = []
        if doc:
            for ent in doc.ents:
                entities.append({
                    'text': ent.text,
                    'label': ent.label_,
                    'start': ent.start_char,
                    'end': ent.end_char,
                    'confidence': 1.0  # spaCy no proporciona confianza directamente
                })
        
        # Análisis de sentimientos
        sentiment = await self._analyze_sentiment(text)
        
        # Detección de intención
        intent, confidence = await self._detect_intent(text, context)
        
        # Extraer palabras clave
        keywords = await self._extract_keywords(text, tokens)
        
        # Características lingüísticas
        linguistic_features = await self._extract_linguistic_features(doc)
        
        # Crear embeddings contextuales (simplificado)
        context_embeddings = await self._create_context_embeddings(doc, context)
        
        return NLPResult(
            text=text,
            tokens=tokens,
            entities=entities,
            sentiment=sentiment,
            intent=intent,
            confidence=confidence,
            keywords=keywords,
            context_embeddings=context_embeddings,
            linguistic_features=linguistic_features
        )
    
    async def process_text(self, text: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Procesa texto y retorna resultado en formato diccionario"""
        try:
            nlp_result = await self.analyze_text(text, context)
            
            # Convertir a diccionario para compatibilidad
            return {
                'text': nlp_result.text,
                'tokens': nlp_result.tokens,
                'entities': nlp_result.entities,
                'sentiment': nlp_result.sentiment,
                'intent': nlp_result.intent,
                'confidence': nlp_result.confidence,
                'keywords': nlp_result.keywords,
                'linguistic_features': nlp_result.linguistic_features
            }
            
        except Exception as e:
            self.logger.error(f"Error procesando texto: {e}")
            return {
                'text': text,
                'tokens': [],
                'entities': [],
                'sentiment': {'polarity': 0.0, 'subjectivity': 0.0},
                'intent': 'unknown',
                'confidence': 0.0,
                'keywords': [],
                'linguistic_features': {}
            }
    
    def _preprocess_text(self, text: str) -> str:
        """Preprocesa el texto para análisis"""
        # Limpiar texto
        text = re.sub(r'\s+', ' ', text)  # Normalizar espacios
        text = text.strip()
        
        # Expandir contracciones comunes
        contractions = {
            "n't": " not",
            "'re": " are",
            "'ve": " have",
            "'ll": " will",
            "'d": " would",
            "'m": " am"
        }
        
        for contraction, expansion in contractions.items():
            text = text.replace(contraction, expansion)
        
        return text
    
    async def _analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Análisis de sentimientos detallado"""
        # Análisis básico con TextBlob
        blob = TextBlob(text)
        
        # Análisis de emociones basado en palabras clave
        emotion_scores = {}
        text_lower = text.lower()
        word_count = len(text.split())
        
        for emotion, keywords in self.emotion_keywords.items():
            score = 0.0
            for keyword in keywords:
                if keyword in text_lower:
                    score += 1.0
            
            # Normalizar por número de palabras (evitar división por cero)
            emotion_scores[emotion] = min(1.0, score / word_count) if word_count > 0 else 0.0
        
        # Calcular intensidad emocional general
        intensity = sum(emotion_scores.values())
        
        return {
            'polarity': float(blob.sentiment.polarity),
            'subjectivity': float(blob.sentiment.subjectivity),
            'emotion_scores': emotion_scores,
            'intensity': min(1.0, intensity),
            'dominant_emotion': max(emotion_scores.items(), key=lambda x: x[1])[0] if emotion_scores else 'neutral'
        }
    
    async def _detect_intent(self, text: str, context: Optional[Dict[str, Any]] = None) -> Tuple[str, float]:
        """Detecta la intención del usuario"""
        text_lower = text.lower()
        best_intent = 'conversation'
        best_confidence = 0.0
        text_length = len(text_lower)
        
        # Buscar patrones de intención
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, text_lower)
                if match:
                    # Calcular confianza basada en la longitud del match (evitar división por cero)
                    confidence = len(match.group(0)) / text_length if text_length > 0 else 0.0
                    
                    if confidence > best_confidence:
                        best_intent = intent
                        best_confidence = confidence
        
        # Ajustar confianza basada en contexto
        if context:
            context_boost = self._calculate_context_boost(best_intent, context)
            best_confidence = min(1.0, best_confidence + context_boost)
        
        return best_intent, best_confidence
    
    def _calculate_context_boost(self, intent: str, context: Dict[str, Any]) -> float:
        """Calcula boost de confianza basado en contexto"""
        boost = 0.0
        
        # Si hay historial de comandos similares
        if 'recent_intents' in context:
            recent_intents = context['recent_intents']
            if intent in recent_intents:
                boost += 0.1
        
        # Si hay personalidad activa que favorece ciertos intents
        if 'personality' in context:
            personality = context['personality']
            if intent == 'conversation' and personality in ['genki_girl', 'deredere']:
                boost += 0.1
            elif intent == 'system_command' and personality in ['kuudere', 'sensei']:
                boost += 0.1
        
        return boost
    
    async def _extract_keywords(self, text: str, tokens: List[str]) -> List[str]:
        """Extrae palabras clave del texto"""
        # Usar frecuencia de tokens
        token_freq = Counter(tokens)
        
        # Filtrar tokens muy comunes o muy raros
        keywords = []
        for token, freq in token_freq.most_common(10):
            if len(token) > 2 and freq >= 1:
                keywords.append(token)
        
        # Agregar entidades nombradas si las hay
        if self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                if ent.text.lower() not in keywords:
                    keywords.append(ent.text.lower())
        
        return keywords[:10]  # Máximo 10 palabras clave
    
    async def _extract_linguistic_features(self, doc) -> Dict[str, Any]:
        """Extrae características lingüísticas del texto"""
        features = {
            'sentence_count': len(list(doc.sents)),
            'word_count': len([token for token in doc if not token.is_punct]),
            'avg_word_length': np.mean([len(token.text) for token in doc if not token.is_punct]),
            'question_marks': doc.text.count('?'),
            'exclamation_marks': doc.text.count('!'),
            'uppercase_ratio': sum(1 for c in doc.text if c.isupper()) / len(doc.text) if doc.text else 0,
            'pos_tags': {}
        }
        
        # Contar etiquetas POS
        pos_counts = Counter([token.pos_ for token in doc])
        features['pos_tags'] = dict(pos_counts)
        
        return features
    
    async def _create_context_embeddings(self, doc, context: Optional[Dict[str, Any]] = None) -> Optional[np.ndarray]:
        """Crea embeddings contextuales simplificados"""
        try:
            # Usar vectores de spaCy si están disponibles
            if doc.has_vector:
                return doc.vector
            else:
                # Crear embedding simple basado en características
                features = []
                features.append(len(doc))  # Longitud del documento
                features.append(len(list(doc.sents)))  # Número de oraciones
                features.append(sum(1 for token in doc if token.is_alpha))  # Palabras alfabéticas
                features.append(sum(1 for token in doc if token.is_digit))  # Números
                
                return np.array(features, dtype=np.float32)
        except Exception as e:
            self.logger.warning(f"Error creando embeddings: {e}")
            return None
    
    async def analyze_conversation_context(self, messages: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analiza el contexto de una conversación completa"""
        if not messages:
            return {}
        
        # Analizar cada mensaje
        analyses = []
        for msg in messages[-10:]:  # Últimos 10 mensajes
            if 'content' in msg:
                analysis = await self.analyze_text(msg['content'])
                analyses.append(analysis)
        
        if not analyses:
            return {}
        
        # Agregar análisis
        context_analysis = {
            'message_count': len(analyses),
            'avg_sentiment_polarity': np.mean([a.sentiment['polarity'] for a in analyses]),
            'avg_sentiment_intensity': np.mean([a.sentiment['intensity'] for a in analyses]),
            'dominant_intents': self._get_dominant_intents(analyses),
            'common_keywords': self._get_common_keywords(analyses),
            'emotional_progression': self._analyze_emotional_progression(analyses),
            'conversation_topics': self._extract_conversation_topics(analyses)
        }
        
        return context_analysis
    
    def _get_dominant_intents(self, analyses: List[NLPResult]) -> List[Tuple[str, float]]:
        """Obtiene las intenciones dominantes en la conversación"""
        intent_counts = Counter([a.intent for a in analyses])
        total = len(analyses)
        
        return [(intent, count/total) for intent, count in intent_counts.most_common(3)]
    
    def _get_common_keywords(self, analyses: List[NLPResult]) -> List[str]:
        """Obtiene palabras clave comunes en la conversación"""
        all_keywords = []
        for analysis in analyses:
            all_keywords.extend(analysis.keywords)
        
        keyword_counts = Counter(all_keywords)
        return [keyword for keyword, count in keyword_counts.most_common(10)]
    
    def _analyze_emotional_progression(self, analyses: List[NLPResult]) -> Dict[str, Any]:
        """Analiza la progresión emocional de la conversación"""
        polarities = [a.sentiment['polarity'] for a in analyses]
        intensities = [a.sentiment['intensity'] for a in analyses]
        
        return {
            'polarity_trend': 'increasing' if polarities[-1] > polarities[0] else 'decreasing' if len(polarities) > 1 else 'stable',
            'intensity_trend': 'increasing' if intensities[-1] > intensities[0] else 'decreasing' if len(intensities) > 1 else 'stable',
            'emotional_stability': np.std(polarities) if len(polarities) > 1 else 0.0,
            'peak_emotion': max(analyses, key=lambda x: x.sentiment['intensity']).sentiment['dominant_emotion']
        }
    
    def _extract_conversation_topics(self, analyses: List[NLPResult]) -> List[str]:
        """Extrae temas principales de la conversación"""
        # Combinar todas las entidades
        all_entities = []
        for analysis in analyses:
            all_entities.extend([ent['text'].lower() for ent in analysis.entities])
        
        # Contar entidades más frecuentes
        entity_counts = Counter(all_entities)
        topics = [entity for entity, count in entity_counts.most_common(5) if count > 1]
        
        return topics
    
    async def generate_contextual_response_hints(self, analysis: NLPResult, 
                                               personality: Optional[str] = None) -> Dict[str, Any]:
        """Genera sugerencias para respuestas contextuales"""
        hints = {
            'response_tone': self._suggest_response_tone(analysis, personality),
            'key_points_to_address': analysis.keywords[:3],
            'emotional_response': self._suggest_emotional_response(analysis),
            'follow_up_questions': self._generate_follow_up_questions(analysis),
            'personality_adjustments': self._suggest_personality_adjustments(analysis, personality)
        }
        
        return hints
    
    def _suggest_response_tone(self, analysis: NLPResult, personality: Optional[str] = None) -> str:
        """Sugiere el tono de respuesta apropiado"""
        sentiment = analysis.sentiment
        
        if sentiment['polarity'] > 0.3:
            return 'positive_enthusiastic'
        elif sentiment['polarity'] < -0.3:
            return 'supportive_empathetic'
        elif analysis.intent == 'question':
            return 'informative_helpful'
        elif analysis.intent == 'system_command':
            return 'professional_efficient'
        else:
            return 'friendly_conversational'
    
    def _suggest_emotional_response(self, analysis: NLPResult) -> str:
        """Sugiere respuesta emocional apropiada"""
        dominant_emotion = analysis.sentiment.get('dominant_emotion', 'neutral')
        
        emotion_responses = {
            'joy': 'share_enthusiasm',
            'anger': 'calm_and_understand',
            'fear': 'reassure_and_support',
            'sadness': 'empathize_and_comfort',
            'surprise': 'acknowledge_and_explain',
            'disgust': 'understand_and_redirect'
        }
        
        # Asegurar que dominant_emotion es string
        if not isinstance(dominant_emotion, str):
            dominant_emotion = str(dominant_emotion)
        
        return emotion_responses.get(dominant_emotion, 'neutral_friendly')
    
    def _generate_follow_up_questions(self, analysis: NLPResult) -> List[str]:
        """Genera preguntas de seguimiento relevantes"""
        questions = []
        
        if analysis.intent == 'question':
            questions.append("¿Te gustaría que profundice en algún aspecto específico?")
        elif analysis.intent == 'computer_control':
            questions.append("¿Necesitas ayuda con algún paso adicional?")
        elif analysis.intent == 'conversation':
            questions.append("¿Hay algo más en lo que pueda ayudarte?")
        
        return questions
    
    def _suggest_personality_adjustments(self, analysis: NLPResult, personality: Optional[str] = None) -> Dict[str, Any]:
        """Sugiere ajustes de personalidad basados en el análisis"""
        adjustments = {}
        
        if personality:
            # Ajustes específicos por personalidad
            if personality == 'tsundere' and analysis.sentiment['polarity'] > 0.5:
                adjustments['embarrassment_level'] = 0.8
            elif personality == 'kuudere' and analysis.sentiment['intensity'] > 0.7:
                adjustments['emotional_expression'] = 0.3
            elif personality == 'genki_girl':
                adjustments['enthusiasm_level'] = min(1.0, analysis.sentiment['intensity'] + 0.3)
        
        return adjustments
    
    def get_nlp_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas del motor NLP"""
        return {
            'initialized': self.initialized,
            'spacy_model': self.nlp.meta['name'] if self.nlp and hasattr(self.nlp, 'meta') else 'basic',
            'supported_intents': list(self.intent_patterns.keys()),
            'emotion_categories': list(self.emotion_keywords.keys())
        }
