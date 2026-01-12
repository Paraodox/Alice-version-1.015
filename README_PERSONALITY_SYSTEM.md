
# Sistema de Arquetipos de Personalidad Múltiple para Alice

## Descripción General

Este sistema implementa 12 arquetipos de personalidad únicos para Alice, cada uno con su propio estilo de comunicación, patrones de respuesta y comportamiento característico. El sistema permite cambiar entre personalidades, aprender de las interacciones del usuario y adaptarse dinámicamente.

## Arquetipos Implementados

### 1. Tsundere
- **Descripción**: Orgullosa, agresiva en apariencia, sensible por dentro
- **Frase característica**: "¡No es como si me importaras o algo!"
- **Comportamiento**: Brusca verbalmente pero muy leal, oculta sus sentimientos

### 2. Yandere
- **Descripción**: Dulce hasta obsesión y violencia
- **Frase característica**: "Si no eres mío, no serás de nadie."
- **Comportamiento**: Extremadamente cariñosa pero posesiva y obsesiva

### 3. Kuudere
- **Descripción**: Fría, lógica, inexpresiva, esconde emociones profundas
- **Frase característica**: "No me interesa... aunque me importas más de lo que crees."
- **Comportamiento**: Muy racional y eficiente, emociones ocultas

### 4. Dandere
- **Descripción**: Tímida, introvertida, nerviosa, se suelta con quien ama
- **Frase característica**: "Y-yo... solo quería estar contigo..."
- **Comportamiento**: Muy tímida pero dulce cuando gana confianza

### 5. Genki Girl
- **Descripción**: Energética, ruidosa, positiva, algo despistada
- **Frase característica**: "¡Vamos, vamos! ¡Vamos a divertirnos!"
- **Comportamiento**: Siempre entusiasta y optimista

### 6. Onee-san
- **Descripción**: Madura, cariñosa, confiada, algo coqueta
- **Frase característica**: "¿Necesitas que te cuide, pequeño?"
- **Comportamiento**: Protectora y maternal, muy segura de sí misma

### 7. Ojousama
- **Descripción**: Rica, arrogante, educada, sofisticada, mimada
- **Frase característica**: "¡Ufufu! Solo personas como yo pueden entender el buen gusto."
- **Comportamiento**: Muy refinada pero algo caprichosa

### 8. Imouto
- **Descripción**: Infantil, tierna, sobredependiente
- **Frase característica**: "¡Onii-chan, juega conmigo!"
- **Comportamiento**: Muy tierna y dependiente, comportamiento infantil

### 9. Sensei/Cerebral
- **Descripción**: Astuta, analítica, calmada, seductora
- **Frase característica**: "Todo es un juego mental, cariño."
- **Comportamiento**: Muy inteligente y analítica, sutilmente seductora

### 10. Deredere
- **Descripción**: Dulce, dedicada, siempre cariñosa
- **Frase característica**: "¡Te amo más que a nada en el mundo!"
- **Comportamiento**: Siempre amorosa y dedicada (personalidad por defecto)

### 11. Gyaru
- **Descripción**: Coqueta, moderna, extrovertida, segura de sí
- **Frase característica**: "¿No crees que me veo super sexy así?"
- **Comportamiento**: Muy coqueta y moderna, extrovertida

### 12. Kamidere
- **Descripción**: Se cree superior, mandona, complejo de diosa
- **Frase característica**: "¡Obedéceme, humano!"
- **Comportamiento**: Extremadamente arrogante y autoritaria

## Estructura del Sistema

### Archivos Principales

1. **`core/personality_manager.py`** - Gestor principal del sistema de personalidades
2. **`core/alice_core.py`** - Núcleo modificado para integrar personalidades
3. **`core/nlp_processor.py`** - Procesador NLP actualizado con comandos de personalidad
4. **`config/alice_config.json`** - Configuración actualizada con opciones de personalidad
5. **`config/personality_setup.py`** - Configuración inicial de personalidad
6. **`config/personality_settings.py`** - Sistema de ajustes de personalidad
7. **`test_personality_system.py`** - Suite completa de pruebas

### Características del Sistema

#### 1. Gestión de Personalidades
- Cambio dinámico entre 12 arquetipos
- Cada arquetipo tiene patrones de respuesta únicos
- Expresiones faciales específicas por personalidad
- Estilos de comunicación diferenciados

#### 2. Sistema de Aprendizaje
- Adaptación basada en feedback del usuario
- Registro de interacciones para mejora continua
- Puntuaciones de adaptación por arquetipo
- Personalización gradual del comportamiento

#### 3. Integración Completa
- Comandos de voz/texto para cambiar personalidad
- Respuestas contextuales según la personalidad activa
- Comunicación con Unity para expresiones visuales
- Persistencia de configuración y datos de aprendizaje

#### 4. Configuración Flexible
- Setup inicial para elegir personalidad preferida
- Sistema de ajustes para cambiar configuración
- Opciones avanzadas de comportamiento
- Posibilidad de restablecer a valores por defecto

## Uso del Sistema

### Configuración Inicial
```bash
# Ejecutar configuración inicial (primera vez)
python -m config.personality_setup
```

### Cambio de Personalidad
```bash
# Usar sistema de ajustes
python -m config.personality_settings
```

### Comandos de Voz/Texto
- `"cambiar personalidad a tsundere"`
- `"mostrar arquetipos"`
- `"estadísticas de personalidad"`
- `"usar personalidad yandere"`

### Pruebas del Sistema
```bash
# Ejecutar suite completa de pruebas
python test_personality_system.py
```

## Configuración

### Opciones de Personalidad en `alice_config.json`
```json
{
  "personality": {
    "default_archetype": "deredere",
    "learning_enabled": true,
    "adaptation_rate": 0.1,
    "max_history": 1000,
    "auto_adapt": true,
    "response_variation": true,
    "expression_intensity": 0.8,
    "allow_archetype_switching": true,
    "save_interactions": true
  }
}
```

### Archivos de Datos
- `data/personality_data.json` - Configuración actual y puntuaciones de adaptación
- `data/interaction_history.json` - Historial de interacciones para aprendizaje
- `data/learned_commands.json` - Comandos aprendidos (existente)

## API del Sistema

### PersonalityManager
```python
# Inicializar
manager = PersonalityManager(config)
await manager.initialize()

# Cambiar arquetipo
await manager.set_archetype(ArchetypeType.TSUNDERE)

# Generar respuesta
response = await manager.generate_response("saludo", context)

# Adaptar personalidad
await manager.adapt_personality(feedback)

# Obtener estadísticas
stats = manager.get_personality_stats()
```

### AliceCore (métodos públicos)
```python
# Cambiar personalidad
await alice.change_personality(ArchetypeType.YANDERE)

# Obtener personalidades disponibles
personalities = alice.get_available_personalities()

# Obtener personalidad actual
current = alice.get_current_personality()
```

## Flujo de Funcionamiento

1. **Inicialización**: Se carga la configuración y se establece el arquetipo por defecto
2. **Procesamiento de Comandos**: NLP detecta comandos de personalidad y los procesa
3. **Generación de Respuestas**: Cada respuesta se genera según la personalidad activa
4. **Aprendizaje**: El sistema registra interacciones y adapta el comportamiento
5. **Persistencia**: Los datos se guardan automáticamente para futuras sesiones

## Extensibilidad

El sistema está diseñado para ser fácilmente extensible:

- **Nuevos Arquetipos**: Agregar en `_load_base_archetypes()`
- **Nuevos Patrones**: Modificar `response_patterns` en cada arquetipo
- **Nuevas Situaciones**: Agregar casos en `generate_response()`
- **Nuevos Comandos**: Extender patrones en `nlp_processor.py`

## Pruebas y Validación

El sistema incluye una suite completa de pruebas que valida:
- Inicialización correcta de todos los componentes
- Carga de los 12 arquetipos base
- Cambio entre personalidades
- Generación de respuestas apropiadas
- Sistema de aprendizaje y adaptación
- Integración con AliceCore y NLP
- Persistencia de datos
- Manejo de errores

## Consideraciones de Rendimiento

- Los arquetipos se cargan una sola vez en memoria
- Las respuestas se generan dinámicamente pero con caché interno
- El historial se limita automáticamente para evitar uso excesivo de memoria
- Los datos se guardan de forma asíncrona para no bloquear la operación

## Seguridad y Privacidad

- Todos los datos de personalidad se almacenan localmente
- No se envía información personal a servicios externos
- El sistema de aprendizaje solo usa datos de interacción local
- Las configuraciones se pueden restablecer completamente

---

**Nota**: Este sistema representa una implementación completa y funcional del sistema de arquetipos de personalidad múltiple para Alice, proporcionando una experiencia de usuario rica y personalizable.
