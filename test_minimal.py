#!/usr/bin/env python3
"""
Test mínimo del sistema de respuestas importando directamente
"""

import asyncio
import sys
import os
from pathlib import Path

# Agregar el directorio actual al path
sys.path.insert(0, str(Path(__file__).parent))

async def test_minimal_response():
    """Prueba mínima del sistema de respuestas"""
    
    print("🤖 Iniciando test mínimo del sistema de respuestas...")
    
    try:
        # Importar directamente desde archivos específicos
        print("📦 Importando módulos...")
        
        # Importar response_generator directamente
        sys.path.insert(0, str(Path(__file__).parent / "core"))
        
        from response_generator import ResponseGenerator, ResponseContext, ResponseType
        print("✅ ResponseGenerator importado")
        
        from memory_manager import MemoryManager
        print("✅ MemoryManager importado")
        
        from nlp_engine import NLPEngine
        print("✅ NLPEngine importado")
        
        from reasoning_engine import ReasoningEngine
        print("✅ ReasoningEngine importado")
        
        from dynamic_personality_manager import DynamicPersonalityManager
        print("✅ DynamicPersonalityManager importado")
        
        # Configuración mínima
        config = {
            "memory": {"max_episodic_memories": 100},
            "nlp_engine": {"language": "es"},
            "reasoning": {"min_confidence": 0.3},
            "personality": {"default_archetype": "helpful_assistant"},
            "response_generator": {"enable_emotional_responses": True}
        }
        
        print("\n🔧 Inicializando módulos...")
        
        # Crear instancias
        memory_manager = MemoryManager(config["memory"])
        nlp_engine = NLPEngine(config["nlp_engine"])
        reasoning_engine = ReasoningEngine(config["reasoning"])
        personality_manager = DynamicPersonalityManager(config["personality"])
        response_generator = ResponseGenerator(config["response_generator"])
        
        # Inicializar
        await memory_manager.initialize()
        print("✅ MemoryManager inicializado")
        
        await nlp_engine.initialize()
        print("✅ NLPEngine inicializado")
        
        await reasoning_engine.initialize()
        print("✅ ReasoningEngine inicializado")
        
        await personality_manager.initialize()
        print("✅ PersonalityManager inicializado")
        
        # Conectar response generator
        response_generator.set_module_references(
            memory_manager, nlp_engine, reasoning_engine, personality_manager
        )
        print("✅ ResponseGenerator configurado")
        
        # Test de respuesta simple
        print("\n💬 Probando respuesta...")
        
        user_input = "Hola Alice"
        print(f"Usuario: {user_input}")
        
        # Procesar con NLP
        nlp_result = await nlp_engine.process_text(user_input)
        
        # Obtener estado emocional
        emotional_state = personality_manager.get_current_emotional_state()
        
        # Crear contexto mínimo
        context = ResponseContext(
            user_input=user_input,
            nlp_result=nlp_result,
            conversation_history=[],
            user_emotional_state=nlp_result.get('sentiment', {'neutral': 0.5}),
            alice_emotional_state=emotional_state,
            current_personality='helpful_assistant',
            memory_context=[],
            reasoning_output=None,
            system_state={'alice_state': 'idle'}
        )
        
        # Generar respuesta
        response = await response_generator.generate_response(context)
        
        # Mostrar resultado
        print(f"\n🤖 Alice: {response.text}")
        print(f"📊 Tipo: {response.response_type.value}")
        print(f"🎯 Confianza: {response.confidence:.2f}")
        print(f"🎭 Personalidad: {response.personality_influence}")
        
        if response.follow_up_suggestions:
            print(f"💡 Sugerencias: {', '.join(response.follow_up_suggestions)}")
        
        # Test adicional con diferentes tipos de input
        test_cases = [
            "¿Cómo funciona tu memoria?",
            "Ayúdame con algo",
            "Gracias por todo",
            "Adiós"
        ]
        
        print(f"\n🔄 Probando {len(test_cases)} casos adicionales...")
        
        for i, test_input in enumerate(test_cases, 1):
            print(f"\n[{i}] Usuario: {test_input}")
            
            nlp_result = await nlp_engine.process_text(test_input)
            context.user_input = test_input
            context.nlp_result = nlp_result
            
            response = await response_generator.generate_response(context)
            print(f"    Alice: {response.text}")
            print(f"    Tipo: {response.response_type.value} | Confianza: {response.confidence:.2f}")
        
        # Cerrar módulos
        print(f"\n🔚 Cerrando módulos...")
        await memory_manager.close()
        
        print(f"\n✅ Test completado exitosamente!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    try:
        result = asyncio.run(test_minimal_response())
        if result:
            print("\n🎉 ¡Sistema de respuestas funcionando correctamente!")
        else:
            print("\n💥 Test falló")
        sys.exit(0 if result else 1)
    except KeyboardInterrupt:
        print("\n⚠️ Test interrumpido")
        sys.exit(1)
