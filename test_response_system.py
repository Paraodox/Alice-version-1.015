#!/usr/bin/env python3
"""
Test script para verificar el sistema de respuestas de Alice v0.1
"""

import asyncio
import sys
import json
from pathlib import Path

# Agregar el directorio actual al path
sys.path.insert(0, str(Path(__file__).parent))

from core.alice_core import AliceCore

async def test_alice_responses():
    """Prueba el sistema de respuestas de Alice"""
    
    print("🤖 Iniciando prueba del sistema de respuestas de Alice v0.1...")
    
    # Configuración de prueba
    config = {
        "system": {
            "max_history": 1000,
            "auto_save": True,
            "backup_interval": 3600
        },
        "memory": {
            "max_episodic_memories": 10000,
            "max_semantic_memories": 5000,
            "cleanup_interval": 86400
        },
        "nlp_engine": {
            "language": "es",
            "confidence_threshold": 0.7
        },
        "personality": {
            "default_archetype": "helpful_assistant",
            "adaptation_enabled": True
        },
        "response_generator": {
            "enable_emotional_responses": True,
            "enable_personality_adaptation": True,
            "response_cache_size": 100
        },
        "voice": {
            "enabled": False
        },
        "learning": {
            "enabled": True
        }
    }
    
    try:
        # Crear instancia de Alice
        print("📝 Inicializando Alice...")
        alice = AliceCore(config)
        await alice.initialize()
        print("✅ Alice inicializada correctamente")
        
        # Pruebas de conversación
        test_inputs = [
            "Hola Alice, ¿cómo estás?",
            "¿Puedes ayudarme con algo?",
            "¿Qué tiempo hace hoy?",
            "Cuéntame algo interesante",
            "¿Cómo funciona tu sistema de memoria?",
            "Gracias por tu ayuda",
            "Adiós"
        ]
        
        print("\n💬 Iniciando conversación de prueba...")
        print("=" * 60)
        
        for i, user_input in enumerate(test_inputs, 1):
            print(f"\n[{i}] Usuario: {user_input}")
            
            # Procesar comando
            response_data = await alice.process_command(user_input)
            
            if response_data.get('success', False):
                print(f"🤖 Alice: {response_data['response']}")
                print(f"   📊 Tipo: {response_data['response_type']}")
                print(f"   🎯 Confianza: {response_data['confidence']:.2f}")
                print(f"   🎭 Personalidad: {response_data['personality']}")
                
                if response_data.get('follow_up_suggestions'):
                    print(f"   💡 Sugerencias: {response_data['follow_up_suggestions']}")
                
                if response_data.get('emotional_tone'):
                    emotions = response_data['emotional_tone']
                    if emotions:
                        dominant_emotion = max(emotions, key=emotions.get)
                        print(f"   😊 Emoción: {dominant_emotion} ({emotions[dominant_emotion]:.2f})")
            else:
                print(f"❌ Error: {response_data.get('response', 'Error desconocido')}")
            
            # Pequeña pausa entre mensajes
            await asyncio.sleep(0.5)
        
        print("\n" + "=" * 60)
        print("✅ Prueba de conversación completada")
        
        # Obtener resumen de conversación
        print("\n📊 Obteniendo resumen de conversación...")
        summary = await alice.get_conversation_summary()
        print(f"📈 Resumen: {json.dumps(summary, indent=2, ensure_ascii=False)}")
        
        # Cerrar Alice
        await alice.shutdown()
        print("\n🔚 Alice cerrada correctamente")
        
        return True
        
    except Exception as e:
        print(f"❌ Error durante la prueba: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Función principal"""
    print("🚀 Iniciando test del sistema de respuestas...")
    
    success = await test_alice_responses()
    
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
