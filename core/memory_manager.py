
"""
Memory Manager - Sistema de memoria avanzado para Alice v0.1
Implementa memoria episódica, semántica y de trabajo con persistencia
"""

import json
import sqlite3
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
from tinydb import TinyDB, Query
import hashlib

try:
    from utils.logger import get_logger
except ImportError:
    import sys
    from pathlib import Path
    sys.path.append(str(Path(__file__).parent.parent))
    from utils.logger import get_logger

@dataclass
class EpisodicMemory:
    """Memoria episódica - eventos específicos y conversaciones"""
    id: str
    timestamp: float
    event_type: str  # 'conversation', 'command', 'interaction', 'learning'
    content: str
    context: Dict[str, Any]
    participants: List[str]
    location: str
    emotional_state: Dict[str, float]
    importance: float  # 0.0-1.0
    tags: List[str]

@dataclass
class SemanticMemory:
    """Memoria semántica - conocimiento general y patrones"""
    id: str
    concept: str
    category: str
    knowledge: Dict[str, Any]
    confidence: float  # 0.0-1.0
    source: str
    last_updated: float
    usage_count: int
    related_concepts: List[str]

@dataclass
class WorkingMemory:
    """Memoria de trabajo - contexto actual de la conversación"""
    current_topic: str
    active_concepts: List[str]
    conversation_context: List[Dict[str, Any]]
    user_preferences: Dict[str, Any]
    session_goals: List[str]
    attention_focus: List[str]

class MemoryManager:
    """Gestor principal del sistema de memoria avanzado"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = get_logger(__name__)
        
        # Bases de datos
        self.db_path = Path("data/alice_memory.db")
        self.episodic_db = TinyDB("data/episodic_memory.json")
        self.semantic_db = TinyDB("data/semantic_memory.json")
        
        # Memoria de trabajo (en RAM)
        self.working_memory = WorkingMemory(
            current_topic="",
            active_concepts=[],
            conversation_context=[],
            user_preferences={},
            session_goals=[],
            attention_focus=[]
        )
        
        # Configuraciones
        self.max_episodic_memories = config.get('max_episodic_memories', 10000)
        self.max_working_context = config.get('max_working_context', 20)
        self.importance_threshold = config.get('importance_threshold', 0.3)
        self.consolidation_interval = config.get('consolidation_interval', 3600)  # 1 hora
        
        # Estado
        self.initialized = False
        self.last_consolidation = time.time()
    
    async def initialize(self):
        """Inicializa el sistema de memoria"""
        self.logger.info("Inicializando sistema de memoria avanzado...")
        
        try:
            # Crear directorio de datos
            Path("data").mkdir(exist_ok=True)
            
            # Inicializar base de datos SQLite
            await self._init_sqlite_db()
            
            # Cargar memoria de trabajo desde sesión anterior
            await self._load_working_memory()
            
            self.initialized = True
            self.logger.info("Sistema de memoria inicializado correctamente")
            
        except Exception as e:
            self.logger.error(f"Error inicializando sistema de memoria: {e}")
            raise
    
    async def _init_sqlite_db(self):
        """Inicializa la base de datos SQLite para memoria persistente"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabla para memoria episódica
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS episodic_memory (
                id TEXT PRIMARY KEY,
                timestamp REAL,
                event_type TEXT,
                content TEXT,
                context TEXT,
                participants TEXT,
                location TEXT,
                emotional_state TEXT,
                importance REAL,
                tags TEXT
            )
        ''')
        
        # Tabla para memoria semántica
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS semantic_memory (
                id TEXT PRIMARY KEY,
                concept TEXT,
                category TEXT,
                knowledge TEXT,
                confidence REAL,
                source TEXT,
                last_updated REAL,
                usage_count INTEGER,
                related_concepts TEXT
            )
        ''')
        
        # Índices para búsquedas eficientes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_episodic_timestamp ON episodic_memory(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_episodic_importance ON episodic_memory(importance)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_semantic_concept ON semantic_memory(concept)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_semantic_category ON semantic_memory(category)')
        
        conn.commit()
        conn.close()
    
    async def store_episodic_memory(self, event_type: str, content: str, 
                                  context: Dict[str, Any], importance: float = 0.5,
                                  tags: List[str] = None) -> str:
        """Almacena una nueva memoria episódica"""
        memory_id = hashlib.md5(f"{time.time()}{content}".encode()).hexdigest()
        
        memory = EpisodicMemory(
            id=memory_id,
            timestamp=time.time(),
            event_type=event_type,
            content=content,
            context=context,
            participants=context.get('participants', ['user']),
            location=context.get('location', 'chat'),
            emotional_state=context.get('emotional_state', {}),
            importance=importance,
            tags=tags or []
        )
        
        # Almacenar en SQLite
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO episodic_memory VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            memory.id, memory.timestamp, memory.event_type, memory.content,
            json.dumps(memory.context), json.dumps(memory.participants),
            memory.location, json.dumps(memory.emotional_state),
            memory.importance, json.dumps(memory.tags)
        ))
        
        conn.commit()
        conn.close()
        
        # Actualizar memoria de trabajo
        self.working_memory.conversation_context.append({
            'type': event_type,
            'content': content,
            'timestamp': memory.timestamp,
            'importance': importance
        })
        
        # Mantener límite de contexto de trabajo
        if len(self.working_memory.conversation_context) > self.max_working_context:
            self.working_memory.conversation_context.pop(0)
        
        self.logger.debug(f"Memoria episódica almacenada: {memory_id}")
        return memory_id
    
    async def store_semantic_memory(self, concept: str, category: str, 
                                  knowledge: Dict[str, Any], confidence: float = 0.8,
                                  source: str = "learning") -> str:
        """Almacena o actualiza memoria semántica"""
        memory_id = hashlib.md5(f"{concept}{category}".encode()).hexdigest()
        
        # Verificar si ya existe
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM semantic_memory WHERE id = ?', (memory_id,))
        existing = cursor.fetchone()
        
        if existing:
            # Actualizar existente
            cursor.execute('''
                UPDATE semantic_memory 
                SET knowledge = ?, confidence = ?, last_updated = ?, usage_count = usage_count + 1
                WHERE id = ?
            ''', (json.dumps(knowledge), confidence, time.time(), memory_id))
        else:
            # Crear nuevo
            memory = SemanticMemory(
                id=memory_id,
                concept=concept,
                category=category,
                knowledge=knowledge,
                confidence=confidence,
                source=source,
                last_updated=time.time(),
                usage_count=1,
                related_concepts=[]
            )
            
            cursor.execute('''
                INSERT INTO semantic_memory VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                memory.id, memory.concept, memory.category,
                json.dumps(memory.knowledge), memory.confidence,
                memory.source, memory.last_updated, memory.usage_count,
                json.dumps(memory.related_concepts)
            ))
        
        conn.commit()
        conn.close()
        
        self.logger.debug(f"Memoria semántica almacenada/actualizada: {concept}")
        return memory_id
    
    async def retrieve_episodic_memories(self, query: str = None, 
                                       event_type: str = None,
                                       time_range: Tuple[float, float] = None,
                                       limit: int = 10) -> List[EpisodicMemory]:
        """Recupera memorias episódicas basadas en criterios"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        sql = "SELECT * FROM episodic_memory WHERE 1=1"
        params = []
        
        if event_type:
            sql += " AND event_type = ?"
            params.append(event_type)
        
        if time_range:
            sql += " AND timestamp BETWEEN ? AND ?"
            params.extend(time_range)
        
        if query:
            sql += " AND (content LIKE ? OR tags LIKE ?)"
            params.extend([f"%{query}%", f"%{query}%"])
        
        sql += " ORDER BY importance DESC, timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        conn.close()
        
        memories = []
        for row in rows:
            memory = EpisodicMemory(
                id=row[0],
                timestamp=row[1],
                event_type=row[2],
                content=row[3],
                context=json.loads(row[4]),
                participants=json.loads(row[5]),
                location=row[6],
                emotional_state=json.loads(row[7]),
                importance=row[8],
                tags=json.loads(row[9])
            )
            memories.append(memory)
        
        return memories
    
    async def retrieve_semantic_knowledge(self, concept: str = None,
                                        category: str = None,
                                        confidence_threshold: float = 0.5) -> List[SemanticMemory]:
        """Recupera conocimiento semántico"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        sql = "SELECT * FROM semantic_memory WHERE confidence >= ?"
        params = [confidence_threshold]
        
        if concept:
            sql += " AND concept LIKE ?"
            params.append(f"%{concept}%")
        
        if category:
            sql += " AND category = ?"
            params.append(category)
        
        sql += " ORDER BY confidence DESC, usage_count DESC"
        
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        conn.close()
        
        memories = []
        for row in rows:
            memory = SemanticMemory(
                id=row[0],
                concept=row[1],
                category=row[2],
                knowledge=json.loads(row[3]),
                confidence=row[4],
                source=row[5],
                last_updated=row[6],
                usage_count=row[7],
                related_concepts=json.loads(row[8])
            )
            memories.append(memory)
        
        return memories
    
    async def update_working_memory(self, topic: str = None, 
                                  concepts: List[str] = None,
                                  user_preferences: Dict[str, Any] = None):
        """Actualiza la memoria de trabajo"""
        if topic:
            self.working_memory.current_topic = topic
        
        if concepts:
            self.working_memory.active_concepts = concepts
        
        if user_preferences:
            self.working_memory.user_preferences.update(user_preferences)
        
        # Actualizar foco de atención basado en conceptos activos
        if concepts:
            self.working_memory.attention_focus = concepts[:5]  # Top 5 conceptos
    
    async def get_contextual_memories(self, current_input: str, limit: int = 5) -> Dict[str, List]:
        """Obtiene memorias relevantes para el contexto actual"""
        # Buscar memorias episódicas relevantes
        episodic = await self.retrieve_episodic_memories(
            query=current_input, 
            limit=limit
        )
        
        # Buscar conocimiento semántico relevante
        semantic = await self.retrieve_semantic_knowledge(
            concept=current_input,
            confidence_threshold=0.6
        )
        
        return {
            'episodic': episodic,
            'semantic': semantic[:limit],
            'working_context': self.working_memory.conversation_context[-5:]
        }
    
    async def consolidate_memories(self):
        """Consolida memorias - transfiere patrones importantes a memoria semántica"""
        if time.time() - self.last_consolidation < self.consolidation_interval:
            return
        
        self.logger.info("Iniciando consolidación de memorias...")
        
        # Buscar patrones en memorias episódicas recientes
        recent_memories = await self.retrieve_episodic_memories(
            time_range=(time.time() - 86400, time.time()),  # Últimas 24 horas
            limit=100
        )
        
        # Analizar patrones y crear conocimiento semántico
        patterns = self._analyze_patterns(recent_memories)
        
        for pattern in patterns:
            await self.store_semantic_memory(
                concept=pattern['concept'],
                category='learned_pattern',
                knowledge=pattern['knowledge'],
                confidence=pattern['confidence'],
                source='consolidation'
            )
        
        self.last_consolidation = time.time()
        self.logger.info(f"Consolidación completada. {len(patterns)} patrones identificados")
    
    def _analyze_patterns(self, memories: List[EpisodicMemory]) -> List[Dict[str, Any]]:
        """Analiza patrones en memorias episódicas"""
        patterns = []
        
        # Agrupar por tipo de evento
        event_groups = {}
        for memory in memories:
            if memory.event_type not in event_groups:
                event_groups[memory.event_type] = []
            event_groups[memory.event_type].append(memory)
        
        # Identificar patrones frecuentes
        for event_type, group_memories in event_groups.items():
            if len(group_memories) >= 3:  # Mínimo 3 ocurrencias
                # Extraer palabras clave comunes
                common_words = self._extract_common_words([m.content for m in group_memories])
                
                if common_words:
                    patterns.append({
                        'concept': f"{event_type}_pattern",
                        'knowledge': {
                            'event_type': event_type,
                            'common_elements': common_words,
                            'frequency': len(group_memories),
                            'avg_importance': sum(m.importance for m in group_memories) / len(group_memories)
                        },
                        'confidence': min(0.9, len(group_memories) / 10)
                    })
        
        return patterns
    
    def _extract_common_words(self, texts: List[str]) -> List[str]:
        """Extrae palabras comunes de una lista de textos"""
        word_counts = {}
        
        for text in texts:
            words = text.lower().split()
            for word in words:
                if len(word) > 3:  # Ignorar palabras muy cortas
                    word_counts[word] = word_counts.get(word, 0) + 1
        
        # Retornar palabras que aparecen en al menos la mitad de los textos
        threshold = len(texts) // 2
        return [word for word, count in word_counts.items() if count >= threshold]
    
    async def _load_working_memory(self):
        """Carga memoria de trabajo desde sesión anterior"""
        working_memory_file = Path("data/working_memory.json")
        
        if working_memory_file.exists():
            try:
                with open(working_memory_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                self.working_memory.current_topic = data.get('current_topic', '')
                self.working_memory.active_concepts = data.get('active_concepts', [])
                self.working_memory.user_preferences = data.get('user_preferences', {})
                self.working_memory.session_goals = data.get('session_goals', [])
                
                self.logger.info("Memoria de trabajo cargada desde sesión anterior")
            except Exception as e:
                self.logger.warning(f"Error cargando memoria de trabajo: {e}")
    
    async def save_working_memory(self):
        """Guarda memoria de trabajo para persistencia entre sesiones"""
        working_memory_file = Path("data/working_memory.json")
        
        try:
            data = {
                'current_topic': self.working_memory.current_topic,
                'active_concepts': self.working_memory.active_concepts,
                'user_preferences': self.working_memory.user_preferences,
                'session_goals': self.working_memory.session_goals,
                'last_saved': time.time()
            }
            
            with open(working_memory_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
            self.logger.debug("Memoria de trabajo guardada")
        except Exception as e:
            self.logger.error(f"Error guardando memoria de trabajo: {e}")
    
    async def cleanup_old_memories(self, days_threshold: int = 30):
        """Limpia memorias antiguas de baja importancia"""
        cutoff_time = time.time() - (days_threshold * 86400)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Eliminar memorias episódicas antiguas de baja importancia
        cursor.execute('''
            DELETE FROM episodic_memory 
            WHERE timestamp < ? AND importance < ?
        ''', (cutoff_time, 0.3))
        
        deleted_episodic = cursor.rowcount
        
        # Eliminar memorias semánticas obsoletas de baja confianza
        cursor.execute('''
            DELETE FROM semantic_memory 
            WHERE last_updated < ? AND confidence < ? AND usage_count < ?
        ''', (cutoff_time, 0.4, 3))
        
        deleted_semantic = cursor.rowcount
        
        conn.commit()
        conn.close()
        
        self.logger.info(f"Limpieza completada: {deleted_episodic} episódicas, {deleted_semantic} semánticas eliminadas")
    
    async def search_memories(self, query: str, memory_types: List[str] = None, limit: int = 5) -> List[Dict[str, Any]]:
        """Busca memorias relevantes para una consulta"""
        if memory_types is None:
            memory_types = ['episodic', 'semantic']
        
        results = []
        
        try:
            # Buscar en memoria episódica
            if 'episodic' in memory_types:
                episodic_memories = await self.retrieve_episodic_memories(query=query, limit=limit//2)
                for memory in episodic_memories:
                    results.append({
                        'type': 'episodic',
                        'content': memory.content,
                        'timestamp': memory.timestamp,
                        'importance': memory.importance,
                        'context': memory.context
                    })
            
            # Buscar en memoria semántica
            if 'semantic' in memory_types:
                semantic_memories = await self.retrieve_semantic_knowledge(concept=query, confidence_threshold=0.5)
                for memory in semantic_memories[:limit//2]:
                    results.append({
                        'type': 'semantic',
                        'content': f"{memory.concept}: {json.dumps(memory.knowledge)}",
                        'timestamp': memory.last_updated,
                        'importance': memory.confidence,
                        'context': {'category': memory.category, 'source': memory.source}
                    })
            
            # Ordenar por importancia
            results.sort(key=lambda x: x['importance'], reverse=True)
            return results[:limit]
            
        except Exception as e:
            self.logger.error(f"Error buscando memorias: {e}")
            return []
    
    async def store_memory(self, memory_data: Dict[str, Any]) -> str:
        """Almacena una memoria basada en el tipo especificado"""
        try:
            memory_type = memory_data.get('type', 'episodic')
            
            if memory_type == 'episodic':
                return await self.store_episodic_memory(
                    event_type=memory_data.get('event_type', 'conversation'),
                    content=memory_data.get('content', ''),
                    context=memory_data.get('context', {}),
                    importance=memory_data.get('importance', 0.5),
                    tags=memory_data.get('tags', [])
                )
            
            elif memory_type == 'semantic':
                return await self.store_semantic_memory(
                    concept=memory_data.get('concept', ''),
                    category=memory_data.get('category', 'general'),
                    knowledge=memory_data.get('knowledge', {}),
                    confidence=memory_data.get('confidence', 0.8),
                    source=memory_data.get('source', 'learning')
                )
            
            else:
                self.logger.warning(f"Tipo de memoria desconocido: {memory_type}")
                return ""
                
        except Exception as e:
            self.logger.error(f"Error almacenando memoria: {e}")
            return ""
    
    async def close(self):
        """Cierre limpio del sistema de memoria"""
        try:
            await self.save_working_memory()
            await self.consolidate_memories()
            self.logger.info("Sistema de memoria cerrado correctamente")
        except Exception as e:
            self.logger.error(f"Error cerrando sistema de memoria: {e}")
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas del sistema de memoria"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Contar memorias episódicas
        cursor.execute('SELECT COUNT(*) FROM episodic_memory')
        episodic_count = cursor.fetchone()[0]
        
        # Contar memorias semánticas
        cursor.execute('SELECT COUNT(*) FROM semantic_memory')
        semantic_count = cursor.fetchone()[0]
        
        # Memoria de trabajo
        working_context_size = len(self.working_memory.conversation_context)
        active_concepts_count = len(self.working_memory.active_concepts)
        
        conn.close()
        
        return {
            'episodic_memories': episodic_count,
            'semantic_memories': semantic_count,
            'working_context_size': working_context_size,
            'active_concepts': active_concepts_count,
            'current_topic': self.working_memory.current_topic,
            'last_consolidation': self.last_consolidation
        }
