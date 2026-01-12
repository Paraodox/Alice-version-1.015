
#!/usr/bin/env python3
"""
Demo de Alice v0.1 - Sistema mejorado con todas las nuevas funcionalidades
Demuestra memoria avanzada, NLP mejorado, razonamiento y personalidades dinámicas
"""

import asyncio
import json
import sys
from pathlib import Path

# Añadir el directorio actual al path
sys.path.insert(0, str(Path(__file__).parent))

from core.alice_core import AliceCore
from utils.logger import get_logger

class AliceV01Demo:
    """Demostración de Alice v0.1"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.alice = None
        
        # Configuración para la demo
        self.config = {
            'memory': {
                'max_episodic_memories': 1000,
                'max_working_context': 20,
                'importance_threshold': 0.3,
                'consolidation_interval': 300  # 5 minutos para demo
            },
            'nlp_engine': {
                'min_confidence': 0.3
            },
            'reasoning': {
                'min_confidence': 0.3,
                'max_reasoning_depth': 5,
                'enable_learning': True
            },
            'personality': {
                'learning_enabled': True,
                'adaptation_rate': 0.1,
                'enable_blending': True,
                'enable_evolution': True,
                'emotion_decay_rate': 0.1,
                'blend_threshold': 0.3,
                'evolution_threshold': 10  # Reducido para demo
            },
            'system_integrations': {
                'safe_mode': True,
                'allowed_directories': [str(Path.home()), '/tmp'],
                'blocked_extensions': ['.exe', '.bat', '.cmd']
            },
            'nlp': {},
            'computer': {},
            'multimedia': {},
            'game': {},
            'unity': {}
        }
    
    async def initialize(self):
        """Inicializa Alice v0.1"""
        print("🚀 Inicializando Alice v0.1...")
        print("=" * 60)
        
        try:
            self.alice = AliceCore(self.config)
            await self.alice.initialize()
            
            print("✅ Alice v0.1 inicializada correctamente!")
            print(f"📊 Módulos cargados:")
            
            # Mostrar estado de módulos
            status = await self.alice._get_system_status()
            for module, initialized in status['modules'].items():
                status_icon = "✅" if initialized else "❌"
                print(f"   {status_icon} {module}")
            
            print()
            return True
            
        except Exception as e:
            print(f"❌ Error inicializando Alice: {e}")
            return False
    
    async def run_demo(self):
        """Ejecuta la demostración completa"""
        if not await self.initialize():
            return
        
        print("🎭 Iniciando demostración de Alice v0.1")
        print("=" * 60)
        
        # Demostrar diferentes funcionalidades
        await self.demo_basic_conversation()
        await self.demo_memory_system()
        await self.demo_nlp_analysis()
        await self.demo_reasoning_engine()
        await self.demo_personality_dynamics()
        await self.demo_system_integrations()
        await self.demo_enhanced_processing()
        
        # Mostrar estadísticas finales
        await self.show_final_stats()
        
        # Cerrar Alice
        await self.alice.shutdown()
        print("\n👋 Demo completada. ¡Gracias por probar Alice v0.1!")
    
    async def demo_basic_conversation(self):
        """Demuestra conversación básica"""
        print("\n💬 DEMO: Conversación Básica")
        print("-" * 40)
        
        test_messages = [
            "Hola Alice, ¿cómo estás?",
            "¿Qué puedes hacer?",
            "Gracias por la información"
        ]
        
        for message in test_messages:
            print(f"👤 Usuario: {message}")
            
            # Usar procesamiento mejorado
            result = await self.alice.process_command_enhanced(message)
            
            if result['success']:
                print(f"🤖 Alice: {result['response']}")
                print(f"   📈 Confianza: {result['nlp_analysis']['confidence']:.2f}")
                print(f"   🎯 Intent: {result['nlp_analysis']['intent']}")
                print(f"   😊 Sentimiento: {result['nlp_analysis']['sentiment']['polarity']:.2f}")
            else:
                print(f"❌ Error: {result.get('error', 'Desconocido')}")
            
            print()
    
    async def demo_memory_system(self):
        """Demuestra el sistema de memoria"""
        print("\n🧠 DEMO: Sistema de Memoria Avanzado")
        print("-" * 40)
        
        # Almacenar algunos recuerdos
        memories_to_store = [
            "Me gusta la música clásica",
            "Trabajo como programador",
            "Mi color favorito es el azul",
            "Tengo una reunión mañana a las 10"
        ]
        
        print("📝 Almacenando recuerdos...")
        for memory in memories_to_store:
            await self.alice.memory_manager.store_episodic_memory(
                event_type="user_info",
                content=memory,
                context={'source': 'demo'},
                importance=0.8
            )
            print(f"   ✅ {memory}")
        
        print("\n🔍 Buscando recuerdos...")
        
        # Buscar recuerdos
        search_queries = ["música", "trabajo", "reunión"]
        
        for query in search_queries:
            memories = await self.alice.memory_manager.retrieve_episodic_memories(
                query=query, limit=3
            )
            print(f"   🔎 '{query}': {len(memories)} recuerdos encontrados")
            for memory in memories:
                print(f"      - {memory.content}")
        
        # Mostrar estadísticas de memoria
        stats = self.alice.memory_manager.get_memory_stats()
        print(f"\n📊 Estadísticas de memoria:")
        print(f"   📚 Memorias episódicas: {stats['episodic_memories']}")
        print(f"   🧠 Memorias semánticas: {stats['semantic_memories']}")
        print(f"   💭 Contexto de trabajo: {stats['working_context_size']}")
    
    async def demo_nlp_analysis(self):
        """Demuestra análisis NLP avanzado"""
        print("\n🔤 DEMO: Análisis NLP Avanzado")
        print("-" * 40)
        
        test_texts = [
            "¡Estoy muy emocionado por este proyecto!",
            "Me siento un poco triste hoy...",
            "¿Podrías ayudarme con mi computadora?",
            "Cambia tu personalidad a tsundere"
        ]
        
        for text in test_texts:
            print(f"📝 Analizando: '{text}'")
            
            analysis = await self.alice.nlp_engine.analyze_text(text)
            
            print(f"   🎯 Intent: {analysis.intent} (confianza: {analysis.confidence:.2f})")
            print(f"   😊 Sentimiento: {analysis.sentiment['polarity']:.2f} (intensidad: {analysis.sentiment['intensity']:.2f})")
            print(f"   🏷️ Palabras clave: {', '.join(analysis.keywords[:3])}")
            
            if analysis.entities:
                entities = [f"{e['text']}({e['label']})" for e in analysis.entities[:2]]
                print(f"   🔍 Entidades: {', '.join(entities)}")
            
            print()
    
    async def demo_reasoning_engine(self):
        """Demuestra el motor de razonamiento"""
        print("\n🤔 DEMO: Motor de Razonamiento")
        print("-" * 40)
        
        reasoning_queries = [
            "El usuario parece frustrado con el sistema",
            "Es la primera vez que interactúo con este usuario",
            "El usuario me pidió ayuda con una tarea compleja"
        ]
        
        for query in reasoning_queries:
            print(f"🤔 Razonando sobre: '{query}'")
            
            context = {
                'user_emotion': 'frustrated' if 'frustrado' in query else 'neutral',
                'interaction_count': 0 if 'primera vez' in query else 5,
                'task_complexity': 'high' if 'compleja' in query else 'medium'
            }
            
            result = await self.alice.reasoning_engine.reason(query, context)
            
            if result:
                print(f"   💡 Conclusión: {result.conclusion}")
                print(f"   📊 Confianza: {result.confidence:.2f}")
                print(f"   🧠 Tipo: {result.reasoning_type.value}")
            else:
                print("   ❓ No se pudo generar conclusión")
            
            print()
    
    async def demo_personality_dynamics(self):
        """Demuestra personalidades dinámicas"""
        print("\n🎭 DEMO: Personalidades Dinámicas")
        print("-" * 40)
        
        # Cambiar personalidad
        print("🔄 Cambiando a personalidad Tsundere...")
        await self.alice.process_command_enhanced("cambia a personalidad tsundere")
        
        # Interacciones que afectan el estado emocional
        emotional_inputs = [
            "¡Eres increíble Alice!",  # Positivo
            "Esto no está funcionando bien...",  # Negativo
            "¿Podrías ayudarme por favor?"  # Neutral
        ]
        
        for input_text in emotional_inputs:
            print(f"👤 Usuario: {input_text}")
            
            result = await self.alice.process_command_enhanced(input_text)
            
            if result['success']:
                print(f"🤖 Alice: {result['response']}")
                
                # Mostrar estado emocional
                emotional_state = result['personality'].get('emotional_state')
                if emotional_state:
                    emotion = emotional_state.get('primary_emotion', 'neutral')
                    intensity = emotional_state.get('intensity', 0)
                    print(f"   😊 Estado emocional: {emotion} (intensidad: {intensity:.2f})")
                
                # Mostrar mezcla de personalidad si existe
                blend = result['personality'].get('personality_blend')
                if blend:
                    print(f"   🎭 Mezcla activa: {blend.get('primary_archetype')} + otros")
            
            print()
        
        # Mostrar estadísticas dinámicas
        if hasattr(self.alice.personality_manager, 'get_dynamic_stats'):
            stats = self.alice.personality_manager.get_dynamic_stats()
            print("📊 Estadísticas de personalidad dinámica:")
            print(f"   😊 Emoción actual: {stats.get('current_emotion', 'neutral')}")
            print(f"   🎭 Mezclas creadas: {stats.get('personality_blends_created', 0)}")
            print(f"   📈 Etapa de evolución: {stats.get('evolution_stage', 'inicial')}")
    
    async def demo_system_integrations(self):
        """Demuestra integraciones del sistema"""
        print("\n🔧 DEMO: Integraciones del Sistema")
        print("-" * 40)
        
        # Información del sistema
        print("💻 Obteniendo información del sistema...")
        result = await self.alice.process_command_enhanced("información del sistema")
        
        if result['success']:
            print("✅ Información obtenida correctamente")
            
            # Mostrar algunas capacidades
            system_info = result['execution'].get('system', {})
            if system_info:
                print(f"   🖥️ Plataforma: {system_info.get('platform', 'Desconocida')}")
                print(f"   🧠 CPUs: {system_info.get('cpu_count', 'N/A')}")
        
        # Estado del sistema
        print("\n📊 Obteniendo estado del sistema...")
        result = await self.alice.process_command_enhanced("estado del sistema")
        
        if result['success']:
            print("✅ Estado obtenido correctamente")
            execution = result.get('execution', {})
            if execution.get('modules'):
                active_modules = sum(1 for status in execution['modules'].values() if status)
                total_modules = len(execution['modules'])
                print(f"   📦 Módulos activos: {active_modules}/{total_modules}")
    
    async def demo_enhanced_processing(self):
        """Demuestra el procesamiento mejorado completo"""
        print("\n⚡ DEMO: Procesamiento Mejorado Completo")
        print("-" * 40)
        
        complex_query = "Recuerdas si mencioné algo sobre música? Me siento nostálgico y me gustaría escuchar algo"
        
        print(f"👤 Usuario: {complex_query}")
        print("\n🔄 Procesando con todos los módulos...")
        
        result = await self.alice.process_command_enhanced(complex_query)
        
        if result['success']:
            print(f"🤖 Alice: {result['response']}")
            
            print(f"\n📊 Análisis completo:")
            print(f"   🎯 Intent: {result['nlp_analysis']['intent']}")
            print(f"   📈 Confianza NLP: {result['nlp_analysis']['confidence']:.2f}")
            print(f"   😊 Sentimiento: {result['nlp_analysis']['sentiment']['polarity']:.2f}")
            print(f"   🏷️ Palabras clave: {', '.join(result['nlp_analysis']['keywords'][:3])}")
            
            if result['reasoning']['conclusion']:
                print(f"   🤔 Razonamiento: {result['reasoning']['conclusion'][:50]}...")
                print(f"   📊 Confianza razonamiento: {result['reasoning']['confidence']:.2f}")
            
            print(f"   🎭 Personalidad: {result['personality']['current_archetype']}")
            print(f"   🧠 ID de memoria: {result['memory_id'][:8]}...")
            print(f"   ⏱️ Tiempo de procesamiento: {result['processing_time']:.3f}s")
        else:
            print(f"❌ Error en procesamiento: {result.get('error', 'Desconocido')}")
    
    async def show_final_stats(self):
        """Muestra estadísticas finales"""
        print("\n📈 ESTADÍSTICAS FINALES")
        print("=" * 60)
        
        # Estadísticas de memoria
        memory_stats = self.alice.memory_manager.get_memory_stats()
        print(f"🧠 Sistema de Memoria:")
        print(f"   📚 Memorias episódicas: {memory_stats['episodic_memories']}")
        print(f"   🧠 Memorias semánticas: {memory_stats['semantic_memories']}")
        print(f"   💭 Contexto activo: {memory_stats['working_context_size']}")
        
        # Estadísticas de razonamiento
        reasoning_stats = self.alice.reasoning_engine.get_reasoning_stats()
        print(f"\n🤔 Motor de Razonamiento:")
        print(f"   📋 Hechos almacenados: {reasoning_stats['facts_count']}")
        print(f"   📏 Reglas disponibles: {reasoning_stats['rules_count']}")
        print(f"   🧠 Razonamientos realizados: {reasoning_stats['reasoning_history_count']}")
        
        # Estadísticas de personalidad
        if hasattr(self.alice.personality_manager, 'get_dynamic_stats'):
            personality_stats = self.alice.personality_manager.get_dynamic_stats()
            print(f"\n🎭 Sistema de Personalidad:")
            print(f"   😊 Estados emocionales: {personality_stats['emotional_states_recorded']}")
            print(f"   🎭 Mezclas creadas: {personality_stats['personality_blends_created']}")
            print(f"   📈 Personalidades evolucionadas: {personality_stats['evolved_personalities']}")
        
        # Estadísticas generales
        print(f"\n📊 Estadísticas Generales:")
        print(f"   💬 Comandos procesados: {len(self.alice.command_history)}")
        print(f"   🚀 Versión: Alice v0.1")
        print(f"   ✅ Estado: Funcionando correctamente")

async def main():
    """Función principal"""
    demo = AliceV01Demo()
    
    try:
        await demo.run_demo()
    except KeyboardInterrupt:
        print("\n\n⏹️ Demo interrumpida por el usuario")
    except Exception as e:
        print(f"\n❌ Error en la demo: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🎭 Alice v0.1 - Sistema de Asistente Virtual Mejorado")
    print("=" * 60)
    print("🚀 Iniciando demostración completa...")
    print("   - Memoria episódica y semántica")
    print("   - NLP avanzado con análisis de sentimientos")
    print("   - Motor de razonamiento")
    print("   - Personalidades dinámicas con evolución")
    print("   - Integraciones del sistema")
    print("=" * 60)
    
    asyncio.run(main())
