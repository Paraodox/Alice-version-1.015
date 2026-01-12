#!/usr/bin/env python3
"""
Test directo del sistema de respuestas sin importar módulos problemáticos
"""

import asyncio
import sys
import os
from pathlib import Path

# Agregar el directorio actual al path
sys.path.insert(0, str(Path(__file__).parent))

# Configurar DISPLAY para evitar errores
os.environ['DISPLAY'] = ':0'

async def test_response_modules():
    """Prueba directa de los módulos de respuesta"""
    
    print("🤖 Iniciando prueba directa de módulos...")
    
    try:
        # Importar módulos directamente
        print("📦 Importando response_generator...")
        from core.response_generator import ResponseGenerator, ResponseContext, ResponseType
        print("✅ ResponseGenerator importado")
        
        print("📦 Importando memory_manager...")
        from core.memory_manager import MemoryManager
        print("✅ MemoryManager importado")
        
        print("📦 Importando nlp_engine...")
        from core.nlp_engine import NLPEngine
        print("✅ NLPEngine importado")
        
        print("📦 Importando reasoning_engine...")
        from core.reasoning_engine import ReasoningEngine
        print("✅ ReasoningEngine importado")
        
        print("📦 Importando dynamic_personality_manager...")
        from core.dynamic_personality_manager import DynamicPersonalityManager
        print("✅ DynamicPersonalityManager importado")
        
        # Configuración básica
        config = {
            "memory": {"max_episodic_memories": 1000},
            "nlp_engine": {"language": "es"},
            "reasoning": {"min_confidence": 0.3},
            "personality": {"default_archetype": "helpful_assistant"},
            "response_generator": {"enable_emotional_responses": True}
        }
        
        # Crear instancias
        print("\n🔧 Creando instancias de módulos...")
        
        memory_manager = MemoryManager(config["memory"])
        print("✅ MemoryManager creado")
        
        nlp_engine = NLPEngine(config["nlp_engine"])
        print("✅ NLPEngine creado")
        
        reasoning_engine = ReasoningEngine(config["reasoning"])
        print("✅ ReasoningEngine creado")
        
        personality_manager = DynamicPersonalityManager(config["personality"])
        print("✅ DynamicPersonalityManager creado")
        
        response_generator = ResponseGenerator(config["response_generator"])
        print("✅ ResponseGenerator creado")
        
        # Inicializar módulos
        print("\n⚙️ Inicializando módulos...")
        
        await memory_manager.initialize()
        print("✅ MemoryManager inicializado")
        
        await nlp_engine.initialize()
        print("✅ NLPEngine inicializado")
        
        await reasoning_engine.initialize()
        print("✅ ReasoningEngine inicializado")
        
        await personality_manager.initialize()
        print("✅ DynamicPersonalityManager inicializado")
        
        # Conectar response_generator con otros módulos
        response_generator.set_module_references(
            memory_manager, nlp_engine, reasoning_engine, personality_manager
        )
        print("✅ ResponseGenerator conectado con otros módulos")
        
        # Prueba básica de respuesta
        print("\n💬 Probando generación de respuesta...")
        
        user_input = "Hola, ¿cómo estás?"
        print(f"Usuario: {user_input}")
        
        # Procesar con NLP
        nlp_result = await nlp_engine.process_text(user_input)
        print(f"✅ NLP procesado: intent={nlp_result.get('intent', 'unknown')}")
        
        # Obtener estado emocional
        emotional_state = personality_manager.get_current_emotional_state()
        print(f"✅ Estado emocional: {emotional_state}")
        
        # Crear contexto
        context = ResponseContext(
            user_input=user_input,
            nlp_result=nlp_result,
            conversation_history=[],
            user_emotional_state=nlp_result.get('sentiment', {}),
            alice_emotional_state=emotional_state,
            current_personality='helpful_assistant',
            memory_context=[],
            reasoning_output=None,
            system_state={'alice_state': 'idle'}
        )
        print("✅ Contexto creado")
        
        # Generar respuesta
        response = await response_generator.generate_response(context)
        print(f"✅ Respuesta generada")
        
        # Mostrar resultado
        print(f"\n🤖 Alice: {response.text}")
        print(f"📊 Tipo: {response.response_type.value}")
        print(f"🎯 Confianza: {response.confidence:.2f}")
        print(f"🎭 Personalidad: {response.personality_influence}")
        
        if response.follow_up_suggestions:
            print(f"💡 Sugerencias: {response.follow_up_suggestions}")
        
        if response.emotional_tone:
            print(f"😊 Tono emocional: {response.emotional_tone}")
        
        # Cerrar módulos
        print("\n🔚 Cerrando módulos...")
        await memory_manager.close()
        print("✅ Módulos cerrados")
        
        return True
        
    except Exception as e:
        print(f"❌ Error durante la prueba: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Función principal"""
    print("🚀 Iniciando test directo del sistema de respuestas...")
    
    success = await test_response_modules()
    
    if success:
        print("\n🎉 ¡Test completado exitosamente!")
        print("✨ El sistema de respuestas conversacionales está funcionando")
    else:
        print("\n💥 Test falló")
        print("🔧 Revisa los errores arriba")
    
    return success

if __name__ == "__main__":
    try:
        result = asyncio.run(main())
        sys.exit(0 if result else 1)
    except KeyboardInterrupt:
        print("\n⚠️ Test interrumpido")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Error crítico: {e}")
        sys.exit(1)
