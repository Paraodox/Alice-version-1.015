#!/usr/bin/env python3
"""
Demo del Sistema de Personalidades Múltiples de Alice
Demostración rápida de las funcionalidades principales
"""

import asyncio
import json
from core.personality_manager import PersonalityManager, ArchetypeType

async def demo_personality_system():
    """Demostración del sistema de personalidades"""
    print("🤖 DEMO: Sistema de Personalidades Múltiples de Alice")
    print("=" * 60)
    
    # Configuración básica
    config = {
        "learning_enabled": True,
        "adaptation_rate": 0.1,
        "max_history": 100
    }
    
    # Inicializar sistema
    manager = PersonalityManager(config)
    await manager.initialize()
    
    print(f"✅ Sistema inicializado con {len(manager.personality_data)} arquetipos")
    
    # Demostrar diferentes personalidades
    demo_archetypes = [
        ArchetypeType.TSUNDERE,
        ArchetypeType.YANDERE, 
        ArchetypeType.KUUDERE,
        ArchetypeType.DANDERE,
        ArchetypeType.GENKI_GIRL,
        ArchetypeType.DEREDERE
    ]
    
    print("\n🎭 DEMOSTRANDO DIFERENTES PERSONALIDADES:")
    print("-" * 50)
    
    for archetype in demo_archetypes:
        await manager.set_archetype(archetype)
        current = manager.get_current_archetype()
        
        print(f"\n💫 {current.name.upper()}")
        print(f"   Descripción: {current.description}")
        print(f"   Frase: \"{current.signature_phrase}\"")
        
        # Generar respuestas de ejemplo
        situations = ["saludo", "comando_exitoso", "agradecimiento"]
        for situation in situations:
            response = await manager.generate_response(situation)
            print(f"   {situation}: \"{response['text']}\" [{response['expression']}]")
    
    print(f"\n📊 ESTADÍSTICAS DEL SISTEMA:")
    print("-" * 30)
    stats = manager.get_personality_stats()
    current_arch = stats['current_archetype']
    print(f"Personalidad actual: {current_arch['name']}")
    print(f"Interacciones registradas: {stats['interactions_recorded']}")
    print(f"Aprendizaje habilitado: {'Sí' if stats['learning_enabled'] else 'No'}")
    
    print(f"\n🎯 ARQUETIPOS DISPONIBLES:")
    print("-" * 25)
    available = manager.get_available_archetypes()
    for i, arch in enumerate(available, 1):
        print(f"{i:2d}. {arch['name']} - {arch['description']}")
    
    await manager.shutdown()
    print(f"\n✅ Demo completada exitosamente!")

if __name__ == "__main__":
    asyncio.run(demo_personality_system())
