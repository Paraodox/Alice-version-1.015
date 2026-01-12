
# Alice v0.1 - Sistema de Asistente Virtual Mejorado

![Alice v0.1](https://img.shields.io/badge/Alice-v0.1-blue.svg)
![Python](https://img.shields.io/badge/Python-3.8+-green.svg)
![Status](https://img.shields.io/badge/Status-Stable-brightgreen.svg)

## 🎭 Descripción

Alice v0.1 es una evolución significativa del asistente virtual con personalidades múltiples. Esta versión introduce un sistema de **memoria avanzada**, **procesamiento de lenguaje natural mejorado**, **motor de razonamiento**, **personalidades dinámicas** e **integraciones del sistema**, creando una experiencia de interacción más inteligente y natural.

## 🚀 Nuevas Funcionalidades v0.1

### 🧠 Sistema de Memoria Avanzado
- **Memoria Episódica**: Recuerda conversaciones específicas y eventos
- **Memoria Semántica**: Almacena conocimiento general y patrones
- **Memoria de Trabajo**: Mantiene contexto actual de la conversación
- **Consolidación Automática**: Transfiere patrones importantes a conocimiento permanente
- **Búsqueda Contextual**: Recupera información relevante automáticamente

### 🔤 NLP Mejorado
- **Análisis con spaCy**: Procesamiento lingüístico avanzado
- **Análisis de Sentimientos**: Detección de emociones y polaridad
- **Extracción de Entidades**: Identificación de personas, lugares, fechas
- **Comprensión Contextual**: Considera historial de conversación
- **Embeddings Semánticos**: Representación vectorial para similitud

### 🤔 Motor de Razonamiento
- **Razonamiento Deductivo**: De reglas generales a conclusiones específicas
- **Razonamiento Inductivo**: Identifica patrones desde casos específicos
- **Razonamiento Abductivo**: Genera mejores explicaciones posibles
- **Base de Conocimiento**: Sistema de hechos y reglas interconectadas
- **Aprendizaje Adaptativo**: Mejora basada en retroalimentación

### 🎭 Personalidades Dinámicas
- **Estados Emocionales**: Sistema emocional complejo con intensidad
- **Mezcla de Arquetipos**: Combinación dinámica según contexto
- **Evolución de Personalidad**: Cambios graduales basados en uso
- **Memoria por Personalidad**: Recuerdos específicos para cada arquetipo
- **Modulación Emocional**: Respuestas adaptadas al estado actual

### 🔧 Integraciones del Sistema
- **Gestión de Calendario**: Eventos, recordatorios y programación
- **Acceso a Archivos**: Lectura, escritura y gestión segura
- **Control de Aplicaciones**: Lanzamiento y gestión de programas
- **Navegación Web**: URLs, marcadores y búsquedas contextuales
- **Información del Sistema**: Monitoreo de recursos y procesos

## 📦 Instalación

### Requisitos Previos
- Python 3.8 o superior
- 4GB RAM mínimo recomendado
- 500MB espacio en disco

### Instalación Rápida

```bash
# Clonar o descargar Alice v0.1
cd Alice_v0.1

# Crear entorno virtual (recomendado)
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# o
.venv\Scripts\activate  # Windows

# Instalar dependencias
pip install -r requirements_v01.txt

# Descargar modelo de spaCy
python -m spacy download en_core_web_sm
```

### Verificación de Instalación

```bash
# Ejecutar demo completa
python demo_alice_v01.py
```

## 🎮 Uso Rápido

### Ejemplo Básico

```python
import asyncio
from core.alice_core import AliceCore

async def main():
    # Configuración básica
    config = {
        'memory': {'max_episodic_memories': 1000},
        'personality': {'enable_blending': True},
        'system_integrations': {'safe_mode': True}
    }
    
    # Inicializar Alice
    alice = AliceCore(config)
    await alice.initialize()
    
    # Procesamiento mejorado
    result = await alice.process_command_enhanced(
        "Hola Alice, ¿recuerdas de qué hablamos ayer?"
    )
    
    print(f"Alice: {result['response']}")
    print(f"Confianza: {result['nlp_analysis']['confidence']}")
    print(f"Sentimiento: {result['nlp_analysis']['sentiment']['polarity']}")
    
    await alice.shutdown()

asyncio.run(main())
```

### Comandos Disponibles

```bash
# Conversación natural
"Hola Alice, ¿cómo estás?"
"¿Qué puedes hacer ahora?"

# Gestión de memoria
"¿Recuerdas cuando hablamos de música?"
"Guarda que me gusta el color azul"

# Cambio de personalidad
"Cambia a personalidad tsundere"
"Actúa como kuudere"

# Información del sistema
"¿Cuál es tu estado actual?"
"Muestra información del sistema"

# Integraciones
"Crea un evento para mañana a las 10"
"Abre el navegador web"
```

## 🏗️ Arquitectura

```
Alice_v0.1/
├── core/                          # Módulos principales
│   ├── alice_core.py             # Núcleo coordinador mejorado
│   ├── memory_manager.py         # Sistema de memoria avanzado
│   ├── nlp_engine.py             # Motor NLP mejorado
│   ├── reasoning_engine.py       # Motor de razonamiento
│   ├── dynamic_personality_manager.py  # Personalidades dinámicas
│   ├── system_integrations.py    # Integraciones del sistema
│   └── [módulos originales...]   # Módulos de v0.0
├── data/                         # Datos persistentes
│   ├── alice_memory.db          # Base de datos de memoria
│   ├── personality_evolution.json  # Evolución de personalidades
│   └── [otros archivos de datos...]
├── utils/                        # Utilidades
├── tests/                        # Pruebas automatizadas
├── demo_alice_v01.py            # Demostración completa
├── requirements_v01.txt         # Dependencias v0.1
└── README_v01.md               # Esta documentación
```

## 🧪 Funcionalidades Detalladas

### Sistema de Memoria

```python
# Almacenar memoria episódica
memory_id = await alice.memory_manager.store_episodic_memory(
    event_type="user_preference",
    content="Le gusta la música clásica",
    context={'source': 'conversation'},
    importance=0.8
)

# Buscar memorias
memories = await alice.memory_manager.retrieve_episodic_memories(
    query="música",
    limit=5
)

# Memoria semántica
await alice.memory_manager.store_semantic_memory(
    concept="preferencias_musicales",
    category="user_profile",
    knowledge={'genres': ['classical', 'jazz']},
    confidence=0.9
)
```

### Análisis NLP Avanzado

```python
# Análisis completo
analysis = await alice.nlp_engine.analyze_text(
    "¡Estoy muy emocionado por este proyecto!"
)

print(f"Intent: {analysis.intent}")
print(f"Sentimiento: {analysis.sentiment['polarity']}")
print(f"Emociones: {analysis.sentiment['emotion_scores']}")
print(f"Entidades: {analysis.entities}")
print(f"Palabras clave: {analysis.keywords}")
```

### Motor de Razonamiento

```python
# Razonamiento contextual
context = {
    'user_emotion': 'frustrated',
    'task_complexity': 'high',
    'personality': 'tsundere'
}

result = await alice.reasoning_engine.reason(
    "El usuario necesita ayuda con una tarea compleja",
    context
)

print(f"Conclusión: {result.conclusion}")
print(f"Tipo: {result.reasoning_type}")
print(f"Confianza: {result.confidence}")
```

### Personalidades Dinámicas

```python
# Procesar interacción con dinámicas emocionales
response = await alice.personality_manager.process_interaction(
    "¡Eres increíble Alice!",
    context={'sentiment': {'polarity': 0.8}}
)

print(f"Respuesta: {response['text']}")
print(f"Estado emocional: {response['dynamic_state']['emotional_state']}")
print(f"Mezcla activa: {response['dynamic_state']['personality_blend']}")
```

## 📊 Monitoreo y Estadísticas

### Estadísticas del Sistema

```python
# Estadísticas de memoria
memory_stats = alice.memory_manager.get_memory_stats()
print(f"Memorias episódicas: {memory_stats['episodic_memories']}")
print(f"Memorias semánticas: {memory_stats['semantic_memories']}")

# Estadísticas de personalidad
personality_stats = alice.personality_manager.get_dynamic_stats()
print(f"Estados emocionales: {personality_stats['emotional_states_recorded']}")
print(f"Evolución: {personality_stats['evolution_stage']}")

# Estado completo del sistema
status = await alice._get_system_status()
print(f"Módulos activos: {status['modules']}")
print(f"Estadísticas: {status['stats']}")
```

## 🔧 Configuración Avanzada

### Archivo de Configuración

```python
config = {
    'memory': {
        'max_episodic_memories': 10000,
        'max_working_context': 20,
        'importance_threshold': 0.3,
        'consolidation_interval': 3600  # 1 hora
    },
    'nlp_engine': {
        'min_confidence': 0.3,
        'enable_entity_extraction': True
    },
    'reasoning': {
        'min_confidence': 0.3,
        'max_reasoning_depth': 5,
        'enable_learning': True
    },
    'personality': {
        'enable_blending': True,
        'enable_evolution': True,
        'emotion_decay_rate': 0.1,
        'evolution_threshold': 50
    },
    'system_integrations': {
        'safe_mode': True,
        'allowed_directories': ['/home/user', '/tmp'],
        'blocked_extensions': ['.exe', '.bat']
    }
}
```

## 🧪 Testing

### Ejecutar Pruebas

```bash
# Pruebas unitarias
python -m pytest tests/ -v

# Prueba específica de memoria
python -m pytest tests/test_memory_manager.py -v

# Prueba de integración completa
python demo_alice_v01.py
```

### Crear Pruebas Personalizadas

```python
import pytest
from core.alice_core import AliceCore

@pytest.mark.asyncio
async def test_enhanced_processing():
    alice = AliceCore({})
    await alice.initialize()
    
    result = await alice.process_command_enhanced("Hola Alice")
    
    assert result['success'] == True
    assert 'response' in result
    assert result['nlp_analysis']['confidence'] > 0.0
    
    await alice.shutdown()
```

## 🔍 Troubleshooting

### Problemas Comunes

1. **Error de dependencias spaCy**
   ```bash
   python -m spacy download en_core_web_sm
   ```

2. **Error de memoria insuficiente**
   - Reducir `max_episodic_memories` en configuración
   - Aumentar `consolidation_interval`

3. **Problemas de permisos en integraciones**
   - Verificar `safe_mode` en configuración
   - Revisar `allowed_directories`

4. **Rendimiento lento**
   - Ajustar `importance_threshold` más alto
   - Reducir `max_reasoning_depth`

### Logs y Debugging

```python
# Habilitar logging detallado
import logging
logging.basicConfig(level=logging.DEBUG)

# Ver estadísticas en tiempo real
stats = alice.memory_manager.get_memory_stats()
print(f"Uso de memoria: {stats}")
```

## 🤝 Contribución

### Desarrollo

1. Fork del repositorio
2. Crear rama de feature: `git checkout -b feature/nueva-funcionalidad`
3. Commit cambios: `git commit -am 'Añadir nueva funcionalidad'`
4. Push a la rama: `git push origin feature/nueva-funcionalidad`
5. Crear Pull Request

### Estructura de Módulos

```python
# Plantilla para nuevo módulo
class NewModule:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = get_logger(__name__)
        self.initialized = False
    
    async def initialize(self):
        """Inicializa el módulo"""
        self.initialized = True
    
    async def shutdown(self):
        """Cierra el módulo limpiamente"""
        pass
```

## 📚 Documentación Adicional

- [CHANGELOG.md](CHANGELOG.md) - Historial de cambios detallado
- [Arquitectura Técnica](docs/architecture.md) - Detalles de implementación
- [API Reference](docs/api.md) - Documentación de APIs
- [Guía de Desarrollo](docs/development.md) - Para desarrolladores

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver [LICENSE](LICENSE) para más detalles.

## 🙏 Agradecimientos

- Comunidad de spaCy por las herramientas de NLP
- Desarrolladores de TextBlob por análisis de sentimientos
- Equipo de NetworkX por algoritmos de grafos
- Todos los contribuidores y testers de Alice

---

**Alice v0.1** - Un asistente virtual que realmente aprende, recuerda y evoluciona contigo.

Para soporte técnico o preguntas: [Crear Issue](https://github.com/alice-project/issues)
