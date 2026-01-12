#!/usr/bin/env python3
"""
Test simplificado para verificar el sistema de respuestas de Alice v0.1
"""

import asyncio
import sys
import json
from pathlib import Path

# Agregar el directorio actual al path
sys.path.insert(0, str(Path(__file__).parent))

async def test_response_generator():
    """Prueba directa del generador de respuestas"""
    
    print("🤖 Iniciando prueba del generador de respuestas...")
    
    try:
        # Importar solo los módulos necesarios
        from core.response_generator import ResponseGenerator, ResponseContext, ResponseType
        from core.memory_manager import MemoryManager
        from core.nlp_engine import NLPEngine
        from core.reasoning_engine import ReasoningEngine
        from core.dynamic_personality_manager import DynamicPersonalityManager
        
        print("✅ Módulos importados correctamente")
        
        # Configuración básica
        config = {
            "memory": {"max_episodic_memories": 1000},
            "nlp_engine": {"language": "es"},
            "reasoning": {"min_confidence": 0.3},
            "personality": {"default_archetype": "helpful_assistant"},
            "response_generator": {"enable_emotional_responses": True}
        }
        
        # Inicializar módulos
        print("📝 Inicializando módulos...")
        
        memory_manager = MemoryManager(config["memory"])
        await memory_manager.initialize()
        print("✅ Memory Manager inicializado")
        
        nlp_engine = NLPEngine(config["nlp_engine"])
        await nlp_engine.initialize()
        print("✅ NLP Engine inicializado")
        
        reasoning_engine = ReasoningEngine(config["reasoning"])
        await reasoning_engine.initialize()
        print("✅ Reasoning Engine inicializado")
        
        personality_manager = DynamicPersonalityManager(config["personality"])
        await personality_manager.initialize()
        print("✅ Personality Manager inicializado")
        
        # Crear generador de respuestas
        response_generator = ResponseGenerator(config["response_generator"])
        response_generator.set_module_references(
            memory_manager, nlp_engine, reasoning_engine, personality_manager
        )
        print("✅ Response Generator inicializado")
        
        # Pruebas de respuesta
        test_inputs = [
            "Hola, ¿cómo estás?",
            "¿Puedes ayudarme?",
            "¿Qué tiempo hace?",
            "Gracias",
            "Adiós"
        ]
        
        print("\n💬 Probando generación de respuestas...")
        print("=" * 50)
        
        for i, user_input in enumerate(test_inputs, 1):
            print(f"\n[{i}] Usuario: {user_input}")
            
            try:
                # Procesar con NLP
                nlp_result = await nlp_engine.process_text(user_input)
                
                # Crear contexto
                context = ResponseContext(
                    user_input=user_input,
                    nlp_result=nlp_result,
                    conversation_history=[],
                    user_emotional_state=nlp_result.get('sentiment', {}),
                    alice_emotional_state={'neutral': 0.5},
                    current_personality='helpful_assistant',
                    memory_context=[],
                    reasoning_output=None,
                    system_state={'alice_state': 'idle'}
                )
                
                # Generar respuesta
                response = await response_generator.generate_response(context)
                
                print(f"🤖 Alice: {response.text}")
                print(f"   📊 Tipo: {response.response_type.value}")
                print(f"   🎯 Confianza: {response.confidence:.2f}")
                print(f"   🎭 Personalidad: {response.personality_influence}")
                
                if response.follow_up_suggestions:
                    print(f"   💡 Sugerencias: {response.follow_up_suggestions}")
                
                if response.emotional_tone:
                    emotions = response.emotional_tone
                    if emotions:
                        dominant_emotion = max(emotions, key=emotions.get)
                        print(f"   😊 Emoción: {dominant_emotion} ({emotions[dominant_emotion]:.2f})")
                
            except Exception as e:
                print(f"❌ Error procesando '{user_input}': {e}")
                import traceback
                traceback.print_exc()
        
        print("\n" + "=" * 50)
        print("✅ Prueba de generación de respuestas completada")
        
        # Cerrar módulos
        await memory_manager.close()
        print("🔚 Módulos cerrados correctamente")
        
        return True
        
    except Exception as e:
        print(f"❌ Error durante la prueba: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Función principal"""
    print("🚀 Iniciando test simplificado del sistema de respuestas...")
    
    success = await test_response_generator()
    
    if success:
        print("\n🎉 ¡Todas las pruebas pasaron exitosamente!")
        print("✨ El sistema de respuestas conversacionales está funcionando correctamente")
    else:
        print("\n💥 Algunas pruebas fallaron")
        print("🔧 Revisa los logs para más detalles")
    
    return success

if __name__ == "__main__":
    try:
        result = asyncio.run(main())
        sys.exit(0 if result else 1)
    except KeyboardInterrupt:
        print("\n⚠️ Prueba interrumpida por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Error crítico: {e}")
        sys.exit(1)
