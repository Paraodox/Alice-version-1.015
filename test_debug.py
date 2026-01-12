#!/usr/bin/env python3
"""
Test con debugging para encontrar el error específico
"""

import asyncio
import sys
from pathlib import Path

# Agregar el directorio actual al path
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / "core"))

async def test_debug():
    """Test con debugging detallado"""
    
    print("🔍 Iniciando test de debugging...")
    
    try:
        from response_generator import ResponseGenerator, ResponseContext, ResponseType
        from memory_manager import MemoryManager
        from nlp_engine import NLPEngine
        from reasoning_engine import ReasoningEngine
        from dynamic_personality_manager import DynamicPersonalityManager
        
        print("✅ Módulos importados")
        
        # Configuración mínima
        config = {
            "memory": {"max_episodic_memories": 100},
            "nlp_engine": {"language": "es"},
            "reasoning": {"min_confidence": 0.3},
            "personality": {"default_archetype": "helpful_assistant"},
            "response_generator": {"enable_emotional_responses": True}
        }
        
        # Inicializar módulos
        memory_manager = MemoryManager(config["memory"])
        await memory_manager.initialize()
        
        nlp_engine = NLPEngine(config["nlp_engine"])
        await nlp_engine.initialize()
        
        reasoning_engine = ReasoningEngine(config["reasoning"])
        await reasoning_engine.initialize()
        
        personality_manager = DynamicPersonalityManager(config["personality"])
        await personality_manager.initialize()
        
        response_generator = ResponseGenerator(config["response_generator"])
        response_generator.set_module_references(
            memory_manager, nlp_engine, reasoning_engine, personality_manager
        )
        
        print("✅ Módulos inicializados")
        
        # Test paso a paso
        user_input = "Hola Alice"
        print(f"\n🔍 Procesando: {user_input}")
        
        # 1. Procesar con NLP
        print("1. Procesando con NLP...")
        nlp_result = await nlp_engine.process_text(user_input)
        print(f"   NLP result: {nlp_result}")
        
        # 2. Obtener estado emocional
        print("2. Obteniendo estado emocional...")
        emotional_state = personality_manager.get_current_emotional_state()
        print(f"   Emotional state: {emotional_state}")
        print(f"   Type: {type(emotional_state)}")
        
        # 3. Crear contexto paso a paso
        print("3. Creando contexto...")
        
        # Verificar sentiment del NLP
        sentiment = nlp_result.get('sentiment', {})
        print(f"   Sentiment: {sentiment}")
        print(f"   Sentiment type: {type(sentiment)}")
        
        context = ResponseContext(
            user_input=user_input,
            nlp_result=nlp_result,
            conversation_history=[],
            user_emotional_state=sentiment,
            alice_emotional_state=emotional_state,
            current_personality='helpful_assistant',
            memory_context=[],
            reasoning_output=None,
            system_state={'alice_state': 'idle'}
        )
        
        print("   Contexto creado exitosamente")
        
        # 4. Determinar tipo de respuesta
        print("4. Determinando tipo de respuesta...")
        try:
            response_type = await response_generator._determine_response_type(context)
            print(f"   Response type: {response_type}")
        except Exception as e:
            print(f"   ❌ Error en _determine_response_type: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        # 5. Generar respuesta completa
        print("5. Generando respuesta completa...")
        try:
            response = await response_generator.generate_response(context)
            print(f"   ✅ Respuesta: {response.text}")
            return True
        except Exception as e:
            print(f"   ❌ Error en generate_response: {e}")
            import traceback
            traceback.print_exc()
            return False
        
    except Exception as e:
        print(f"❌ Error general: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    result = asyncio.run(test_debug())
    sys.exit(0 if result else 1)
