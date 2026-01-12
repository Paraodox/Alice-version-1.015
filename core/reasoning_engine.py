
"""
Reasoning Engine - Motor de razonamiento y lógica para Alice v0.1
Implementa inferencia básica, sentido común y toma de decisiones
"""

import json
import time
from typing import Dict, List, Any, Optional, Tuple, Set
from dataclasses import dataclass
from enum import Enum
import networkx as nx
from collections import defaultdict, deque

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
    
    np = NumpyStub()
    NUMPY_AVAILABLE = False

try:
    from utils.logger import get_logger
except ImportError:
    import sys
    from pathlib import Path
    sys.path.append(str(Path(__file__).parent.parent))
    from utils.logger import get_logger

class ReasoningType(Enum):
    """Tipos de razonamiento disponibles"""
    DEDUCTIVE = "deductive"  # De general a específico
    INDUCTIVE = "inductive"  # De específico a general
    ABDUCTIVE = "abductive"  # Mejor explicación posible
    ANALOGICAL = "analogical"  # Por analogía
    CAUSAL = "causal"  # Causa-efecto

@dataclass
class Fact:
    """Hecho o conocimiento en la base de conocimiento"""
    id: str
    content: str
    category: str
    confidence: float  # 0.0-1.0
    source: str
    timestamp: float
    dependencies: List[str]  # IDs de hechos de los que depende

@dataclass
class Rule:
    """Regla de inferencia"""
    id: str
    name: str
    conditions: List[str]  # Condiciones que deben cumplirse
    conclusions: List[str]  # Conclusiones que se derivan
    confidence: float
    reasoning_type: ReasoningType

@dataclass
class ReasoningResult:
    """Resultado de un proceso de razonamiento"""
    conclusion: str
    confidence: float
    reasoning_chain: List[str]
    facts_used: List[str]
    rules_applied: List[str]
    reasoning_type: ReasoningType

class ReasoningEngine:
    """Motor de razonamiento y lógica de Alice"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = get_logger(__name__)
        
        # Base de conocimiento
        self.facts: Dict[str, Fact] = {}
        self.rules: Dict[str, Rule] = {}
        self.knowledge_graph = nx.DiGraph()
        
        # Configuraciones
        self.min_confidence = config.get('min_confidence', 0.3)
        self.max_reasoning_depth = config.get('max_reasoning_depth', 5)
        self.enable_learning = config.get('enable_learning', True)
        
        # Estado
        self.initialized = False
        self.reasoning_history: List[ReasoningResult] = []
    
    async def initialize(self):
        """Inicializa el motor de razonamiento"""
        self.logger.info("Inicializando motor de razonamiento...")
        
        try:
            # Cargar reglas básicas de sentido común
            await self._load_common_sense_rules()
            
            # Cargar hechos básicos
            await self._load_basic_facts()
            
            # Construir grafo de conocimiento
            await self._build_knowledge_graph()
            
            self.initialized = True
            self.logger.info("Motor de razonamiento inicializado correctamente")
            
        except Exception as e:
            self.logger.error(f"Error inicializando motor de razonamiento: {e}")
            raise
    
    async def _load_common_sense_rules(self):
        """Carga reglas básicas de sentido común"""
        
        # Reglas de causa-efecto
        self.add_rule(Rule(
            id="cause_effect_1",
            name="Si el usuario está frustrado, ofrecer ayuda",
            conditions=["user_emotion:frustrated", "task_failed"],
            conclusions=["offer_help", "show_empathy"],
            confidence=0.8,
            reasoning_type=ReasoningType.CAUSAL
        ))
        
        self.add_rule(Rule(
            id="cause_effect_2",
            name="Si una tarea es compleja, dividir en pasos",
            conditions=["task_complexity:high"],
            conclusions=["break_into_steps", "provide_guidance"],
            confidence=0.9,
            reasoning_type=ReasoningType.DEDUCTIVE
        ))
        
        # Reglas de personalidad
        self.add_rule(Rule(
            id="personality_1",
            name="Tsundere responde defensivamente a cumplidos",
            conditions=["personality:tsundere", "input_type:compliment"],
            conclusions=["response_tone:defensive", "show_embarrassment"],
            confidence=0.85,
            reasoning_type=ReasoningType.DEDUCTIVE
        ))
        
        self.add_rule(Rule(
            id="personality_2",
            name="Kuudere mantiene compostura en situaciones emocionales",
            conditions=["personality:kuudere", "emotional_intensity:high"],
            conclusions=["response_tone:calm", "suppress_emotion"],
            confidence=0.8,
            reasoning_type=ReasoningType.DEDUCTIVE
        ))
        
        # Reglas de contexto
        self.add_rule(Rule(
            id="context_1",
            name="Si es primera interacción, ser más formal",
            conditions=["interaction_count:0"],
            conclusions=["formality_level:high", "introduce_capabilities"],
            confidence=0.7,
            reasoning_type=ReasoningType.DEDUCTIVE
        ))
        
        # Reglas de aprendizaje
        self.add_rule(Rule(
            id="learning_1",
            name="Si el usuario corrige información, actualizar conocimiento",
            conditions=["input_type:correction", "confidence_level:low"],
            conclusions=["update_knowledge", "thank_for_correction"],
            confidence=0.9,
            reasoning_type=ReasoningType.INDUCTIVE
        ))
        
        # Reglas de seguridad
        self.add_rule(Rule(
            id="safety_1",
            name="No ejecutar comandos potencialmente dañinos",
            conditions=["command_type:system_critical", "safety_risk:high"],
            conclusions=["refuse_execution", "explain_safety_concern"],
            confidence=1.0,
            reasoning_type=ReasoningType.DEDUCTIVE
        ))
    
    async def _load_basic_facts(self):
        """Carga hechos básicos sobre el sistema y el mundo"""
        
        # Hechos sobre Alice
        self.add_fact(Fact(
            id="alice_nature",
            content="Alice es un asistente virtual con personalidades múltiples",
            category="system",
            confidence=1.0,
            source="system_definition",
            timestamp=time.time(),
            dependencies=[]
        ))
        
        self.add_fact(Fact(
            id="alice_capabilities",
            content="Alice puede controlar computadora, analizar multimedia y asistir en juegos",
            category="capabilities",
            confidence=1.0,
            source="system_definition",
            timestamp=time.time(),
            dependencies=[]
        ))
        
        # Hechos sobre personalidades
        personalities = ["tsundere", "yandere", "kuudere", "dandere", "genki_girl", 
                        "onee_san", "ojousama", "imouto", "sensei", "deredere", "gyaru", "kamidere"]
        
        for personality in personalities:
            self.add_fact(Fact(
                id=f"personality_{personality}",
                content=f"{personality} es un arquetipo de personalidad disponible",
                category="personality",
                confidence=1.0,
                source="system_definition",
                timestamp=time.time(),
                dependencies=[]
            ))
        
        # Hechos de sentido común
        self.add_fact(Fact(
            id="politeness_principle",
            content="Ser cortés mejora la interacción social",
            category="social",
            confidence=0.9,
            source="common_sense",
            timestamp=time.time(),
            dependencies=[]
        ))
        
        self.add_fact(Fact(
            id="help_principle",
            content="Ofrecer ayuda cuando alguien tiene dificultades es apropiado",
            category="social",
            confidence=0.9,
            source="common_sense",
            timestamp=time.time(),
            dependencies=[]
        ))
    
    def add_fact(self, fact: Fact):
        """Añade un hecho a la base de conocimiento"""
        self.facts[fact.id] = fact
        self.knowledge_graph.add_node(fact.id, type='fact', data=fact)
        
        # Añadir dependencias como aristas
        for dep_id in fact.dependencies:
            if dep_id in self.facts:
                self.knowledge_graph.add_edge(dep_id, fact.id)
    
    def add_rule(self, rule: Rule):
        """Añade una regla a la base de conocimiento"""
        self.rules[rule.id] = rule
        self.knowledge_graph.add_node(rule.id, type='rule', data=rule)
    
    async def _build_knowledge_graph(self):
        """Construye el grafo de conocimiento conectando hechos y reglas"""
        for rule_id, rule in self.rules.items():
            # Conectar condiciones con la regla
            for condition in rule.conditions:
                # Buscar hechos que coincidan con la condición
                matching_facts = self._find_matching_facts(condition)
                for fact_id in matching_facts:
                    self.knowledge_graph.add_edge(fact_id, rule_id)
    
    def _find_matching_facts(self, condition: str) -> List[str]:
        """Encuentra hechos que coinciden con una condición"""
        matching_facts = []
        
        for fact_id, fact in self.facts.items():
            if self._condition_matches_fact(condition, fact):
                matching_facts.append(fact_id)
        
        return matching_facts
    
    def _condition_matches_fact(self, condition: str, fact: Fact) -> bool:
        """Verifica si una condición coincide con un hecho"""
        # Implementación simple de matching
        condition_lower = condition.lower()
        fact_content_lower = fact.content.lower()
        
        # Matching por palabras clave
        if ':' in condition:
            key, value = condition.split(':', 1)
            return key.lower() in fact_content_lower and value.lower() in fact_content_lower
        else:
            return condition_lower in fact_content_lower
    
    async def reason(self, query: str, context: Dict[str, Any] = None, reasoning_type: str = None) -> Optional[ReasoningResult]:
        """Realiza razonamiento sobre una consulta"""
        if not self.initialized:
            await self.initialize()
        
        self.logger.debug(f"Iniciando razonamiento para: {query}")
        
        # Convertir contexto en hechos temporales
        temp_facts = []
        if context:
            temp_facts = await self._context_to_facts(context)
        
        # Intentar diferentes tipos de razonamiento
        reasoning_methods = [
            self._deductive_reasoning,
            self._inductive_reasoning,
            self._abductive_reasoning,
            self._analogical_reasoning
        ]
        
        best_result = None
        best_confidence = 0.0
        
        for method in reasoning_methods:
            try:
                result = await method(query, temp_facts)
                if result and result.confidence > best_confidence:
                    best_result = result
                    best_confidence = result.confidence
            except Exception as e:
                self.logger.warning(f"Error en método de razonamiento {method.__name__}: {e}")
        
        if best_result:
            self.reasoning_history.append(best_result)
            self.logger.debug(f"Razonamiento completado: {best_result.conclusion}")
        
        return best_result
    
    async def _context_to_facts(self, context: Dict[str, Any]) -> List[Fact]:
        """Convierte contexto en hechos temporales"""
        temp_facts = []
        
        for key, value in context.items():
            fact = Fact(
                id=f"temp_{key}_{time.time()}",
                content=f"{key}: {value}",
                category="temporary",
                confidence=0.8,
                source="context",
                timestamp=time.time(),
                dependencies=[]
            )
            temp_facts.append(fact)
        
        return temp_facts
    
    async def _deductive_reasoning(self, query: str, temp_facts: List[Fact]) -> Optional[ReasoningResult]:
        """Razonamiento deductivo: de general a específico"""
        
        # Buscar reglas aplicables
        applicable_rules = []
        
        for rule_id, rule in self.rules.items():
            if rule.reasoning_type == ReasoningType.DEDUCTIVE:
                if self._can_apply_rule(rule, temp_facts):
                    applicable_rules.append(rule)
        
        if not applicable_rules:
            return None
        
        # Aplicar la regla con mayor confianza
        best_rule = max(applicable_rules, key=lambda r: r.confidence)
        
        # Generar conclusión
        conclusion = self._generate_conclusion(best_rule, query)
        
        return ReasoningResult(
            conclusion=conclusion,
            confidence=best_rule.confidence,
            reasoning_chain=[f"Aplicando regla: {best_rule.name}"],
            facts_used=[f.id for f in temp_facts],
            rules_applied=[best_rule.id],
            reasoning_type=ReasoningType.DEDUCTIVE
        )
    
    async def _inductive_reasoning(self, query: str, temp_facts: List[Fact]) -> Optional[ReasoningResult]:
        """Razonamiento inductivo: de específico a general"""
        
        # Buscar patrones en hechos similares
        similar_facts = self._find_similar_facts(query)
        
        if len(similar_facts) < 2:
            return None
        
        # Extraer patrón común
        pattern = self._extract_pattern(similar_facts)
        
        if not pattern:
            return None
        
        conclusion = f"Basado en patrones observados: {pattern}"
        confidence = min(0.8, len(similar_facts) / 10)  # Más ejemplos = mayor confianza
        
        return ReasoningResult(
            conclusion=conclusion,
            confidence=confidence,
            reasoning_chain=[f"Patrón identificado en {len(similar_facts)} casos similares"],
            facts_used=[f.id for f in similar_facts],
            rules_applied=[],
            reasoning_type=ReasoningType.INDUCTIVE
        )
    
    async def _abductive_reasoning(self, query: str, temp_facts: List[Fact]) -> Optional[ReasoningResult]:
        """Razonamiento abductivo: mejor explicación posible"""
        
        # Generar hipótesis posibles
        hypotheses = self._generate_hypotheses(query, temp_facts)
        
        if not hypotheses:
            return None
        
        # Evaluar cada hipótesis
        best_hypothesis = None
        best_score = 0.0
        
        for hypothesis in hypotheses:
            score = self._evaluate_hypothesis(hypothesis, temp_facts)
            if score > best_score:
                best_hypothesis = hypothesis
                best_score = score
        
        if not best_hypothesis:
            return None
        
        return ReasoningResult(
            conclusion=f"La explicación más probable es: {best_hypothesis}",
            confidence=best_score,
            reasoning_chain=["Evaluando explicaciones posibles", f"Mejor explicación: {best_hypothesis}"],
            facts_used=[f.id for f in temp_facts],
            rules_applied=[],
            reasoning_type=ReasoningType.ABDUCTIVE
        )
    
    async def _analogical_reasoning(self, query: str, temp_facts: List[Fact]) -> Optional[ReasoningResult]:
        """Razonamiento por analogía"""
        
        # Buscar situaciones análogas en el historial
        analogous_cases = self._find_analogous_cases(query)
        
        if not analogous_cases:
            return None
        
        # Usar la analogía más similar
        best_analogy = max(analogous_cases, key=lambda x: x['similarity'])
        
        conclusion = f"Por analogía con situación similar: {best_analogy['conclusion']}"
        confidence = best_analogy['similarity'] * 0.7  # Reducir confianza por ser analogía
        
        return ReasoningResult(
            conclusion=conclusion,
            confidence=confidence,
            reasoning_chain=[f"Analogía con caso: {best_analogy['case']}"],
            facts_used=[],
            rules_applied=[],
            reasoning_type=ReasoningType.ANALOGICAL
        )
    
    def _can_apply_rule(self, rule: Rule, temp_facts: List[Fact]) -> bool:
        """Verifica si una regla puede aplicarse dado el contexto"""
        
        # Combinar hechos permanentes y temporales
        all_facts = list(self.facts.values()) + temp_facts
        
        # Verificar que todas las condiciones se cumplan
        for condition in rule.conditions:
            condition_met = False
            
            for fact in all_facts:
                if self._condition_matches_fact(condition, fact):
                    condition_met = True
                    break
            
            if not condition_met:
                return False
        
        return True
    
    def _generate_conclusion(self, rule: Rule, query: str) -> str:
        """Genera una conclusión basada en una regla aplicada"""
        
        # Combinar las conclusiones de la regla
        conclusions = " y ".join(rule.conclusions)
        
        return f"Basado en {rule.name}: {conclusions}"
    
    def _find_similar_facts(self, query: str) -> List[Fact]:
        """Encuentra hechos similares a la consulta"""
        similar_facts = []
        query_words = set(query.lower().split())
        
        for fact in self.facts.values():
            fact_words = set(fact.content.lower().split())
            
            # Calcular similitud por intersección de palabras
            intersection = query_words.intersection(fact_words)
            if len(intersection) >= 2:  # Al menos 2 palabras en común
                similar_facts.append(fact)
        
        return similar_facts
    
    def _extract_pattern(self, facts: List[Fact]) -> Optional[str]:
        """Extrae un patrón común de una lista de hechos"""
        if len(facts) < 2:
            return None
        
        # Buscar palabras comunes
        word_counts = defaultdict(int)
        
        for fact in facts:
            words = fact.content.lower().split()
            for word in words:
                if len(word) > 3:  # Ignorar palabras muy cortas
                    word_counts[word] += 1
        
        # Encontrar palabras que aparecen en la mayoría de hechos
        threshold = len(facts) // 2
        common_words = [word for word, count in word_counts.items() if count >= threshold]
        
        if common_words:
            return f"Patrón común: {', '.join(common_words[:3])}"
        
        return None
    
    def _generate_hypotheses(self, query: str, temp_facts: List[Fact]) -> List[str]:
        """Genera hipótesis posibles para explicar la consulta"""
        hypotheses = []
        
        # Hipótesis basadas en reglas existentes
        for rule in self.rules.values():
            for conclusion in rule.conclusions:
                if any(word in query.lower() for word in conclusion.split('_')):
                    hypotheses.append(f"Aplicar {conclusion}")
        
        # Hipótesis basadas en hechos temporales
        for fact in temp_facts:
            if fact.category == "temporary":
                hypotheses.append(f"Considerar {fact.content}")
        
        return hypotheses[:5]  # Máximo 5 hipótesis
    
    def _evaluate_hypothesis(self, hypothesis: str, temp_facts: List[Fact]) -> float:
        """Evalúa qué tan bien una hipótesis explica los hechos"""
        score = 0.0
        
        # Puntuación basada en coincidencias con hechos
        hypothesis_words = set(hypothesis.lower().split())
        
        for fact in temp_facts:
            fact_words = set(fact.content.lower().split())
            intersection = hypothesis_words.intersection(fact_words)
            
            if intersection:
                score += len(intersection) / len(hypothesis_words)
        
        return min(1.0, score)
    
    def _find_analogous_cases(self, query: str) -> List[Dict[str, Any]]:
        """Encuentra casos análogos en el historial de razonamiento"""
        analogous_cases = []
        
        for past_result in self.reasoning_history:
            # Calcular similitud simple
            query_words = set(query.lower().split())
            conclusion_words = set(past_result.conclusion.lower().split())
            
            intersection = query_words.intersection(conclusion_words)
            if intersection:
                similarity = len(intersection) / len(query_words.union(conclusion_words))
                
                analogous_cases.append({
                    'case': past_result.conclusion,
                    'conclusion': past_result.conclusion,
                    'similarity': similarity
                })
        
        return analogous_cases
    
    async def learn_from_feedback(self, reasoning_result: ReasoningResult, 
                                feedback: str, success: bool):
        """Aprende de retroalimentación sobre resultados de razonamiento"""
        if not self.enable_learning:
            return
        
        # Ajustar confianza de reglas usadas
        for rule_id in reasoning_result.rules_applied:
            if rule_id in self.rules:
                rule = self.rules[rule_id]
                
                if success:
                    # Incrementar confianza ligeramente
                    rule.confidence = min(1.0, rule.confidence + 0.05)
                else:
                    # Decrementar confianza
                    rule.confidence = max(0.1, rule.confidence - 0.1)
        
        # Crear nuevo hecho basado en la experiencia
        if feedback:
            new_fact = Fact(
                id=f"learned_{time.time()}",
                content=f"Experiencia: {feedback}",
                category="learned",
                confidence=0.7 if success else 0.3,
                source="user_feedback",
                timestamp=time.time(),
                dependencies=reasoning_result.facts_used
            )
            
            self.add_fact(new_fact)
        
        self.logger.info(f"Aprendizaje completado. Éxito: {success}")
    
    async def explain_reasoning(self, reasoning_result: ReasoningResult) -> str:
        """Genera una explicación del proceso de razonamiento"""
        explanation = f"Tipo de razonamiento: {reasoning_result.reasoning_type.value}\n"
        explanation += f"Confianza: {reasoning_result.confidence:.2f}\n"
        explanation += f"Conclusión: {reasoning_result.conclusion}\n\n"
        
        explanation += "Proceso de razonamiento:\n"
        for i, step in enumerate(reasoning_result.reasoning_chain, 1):
            explanation += f"{i}. {step}\n"
        
        if reasoning_result.facts_used:
            explanation += f"\nHechos utilizados: {len(reasoning_result.facts_used)}\n"
        
        if reasoning_result.rules_applied:
            explanation += f"Reglas aplicadas: {len(reasoning_result.rules_applied)}\n"
        
        return explanation
    
    def get_reasoning_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas del motor de razonamiento"""
        return {
            'facts_count': len(self.facts),
            'rules_count': len(self.rules),
            'reasoning_history_count': len(self.reasoning_history),
            'knowledge_graph_nodes': self.knowledge_graph.number_of_nodes(),
            'knowledge_graph_edges': self.knowledge_graph.number_of_edges(),
            'avg_reasoning_confidence': np.mean([r.confidence for r in self.reasoning_history]) if self.reasoning_history else 0.0
        }
