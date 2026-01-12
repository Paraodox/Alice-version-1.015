#!/usr/bin/env python3
"""
Alice v0.1 Launcher Simplificado - Sin dependencias GUI
Launcher para probar el sistema de respuestas conversacionales
"""

import asyncio
import sys
import json
from pathlib import Path
from datetime import datetime

# Colores para terminal
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

class AliceSimpleLauncher:
    """Launcher simplificado para Alice v0.1"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.chat_history = []
        self.debug_mode = False
        
        # Agregar paths
        sys.path.insert(0, str(self.project_root))
        sys.path.insert(0, str(self.project_root / "core"))
        
        # Configuración simplificada
        self.config = {
            "memory": {"max_episodic_memories": 1000},
            "nlp_engine": {"language": "es"},
            "reasoning": {"min_confidence": 0.3},
            "personality": {"default_archetype": "helpful_assistant"},
            "response_generator": {"enable_emotional_responses": True}
        }
        
        # Módulos de Alice
        self.memory_manager = None
        self.nlp_engine = None
        self.reasoning_engine = None
        self.personality_manager = None
        self.response_generator = None

    def print_banner(self):
        """Mostrar banner de Alice v0.1"""
        banner = f"""
{Colors.HEADER}╔══════════════════════════════════════════════════════════════╗
║                    🤖 ALICE v0.1 SIMPLE 🤖                    ║
║              Sistema de Respuestas Conversacionales           ║
║                                                                ║
║  💬 Generación de Respuestas       🎭 Personalidades          ║
║  🧠 Sistema de Memoria             🔍 Motor de Razonamiento    ║
╚══════════════════════════════════════════════════════════════╝{Colors.ENDC}

{Colors.OKCYAN}Chat Interactivo - Escribe 'exit' para salir{Colors.ENDC}
"""
        print(banner)

    def print_status(self, message: str, status_type: str = "info"):
        """Imprimir mensaje con color según el tipo"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if status_type == "success":
            print(f"{Colors.OKGREEN}[{timestamp}] ✓ {message}{Colors.ENDC}")
        elif status_type == "error":
            print(f"{Colors.FAIL}[{timestamp}] ✗ {message}{Colors.ENDC}")
        elif status_type == "warning":
            print(f"{Colors.WARNING}[{timestamp}] ⚠ {message}{Colors.ENDC}")
        elif status_type == "info":
            print(f"{Colors.OKBLUE}[{timestamp}] ℹ {message}{Colors.ENDC}")

    async def initialize_alice(self):
        """Inicializar módulos de Alice"""
        try:
            self.print_status("Inicializando módulos de Alice...", "info")
            
            # Importar módulos
            from memory_manager import MemoryManager
            from nlp_engine import NLPEngine
            from reasoning_engine import ReasoningEngine
            from dynamic_personality_manager import DynamicPersonalityManager
            from response_generator import ResponseGenerator, ResponseContext
            
            # Crear instancias
            self.memory_manager = MemoryManager(self.config["memory"])
            self.nlp_engine = NLPEngine(self.config["nlp_engine"])
            self.reasoning_engine = ReasoningEngine(self.config["reasoning"])
            self.personality_manager = DynamicPersonalityManager(self.config["personality"])
            self.response_generator = ResponseGenerator(self.config["response_generator"])
            
            # Inicializar
            await self.memory_manager.initialize()
            self.print_status("Memory Manager inicializado", "success")
            
            await self.nlp_engine.initialize()
            self.print_status("NLP Engine inicializado", "success")
            
            await self.reasoning_engine.initialize()
            self.print_status("Reasoning Engine inicializado", "success")
            
            await self.personality_manager.initialize()
            self.print_status("Personality Manager inicializado", "success")
            
            # Conectar response generator
            self.response_generator.set_module_references(
                self.memory_manager, self.nlp_engine, 
                self.reasoning_engine, self.personality_manager
            )
            self.print_status("Response Generator configurado", "success")
            
            return True
            
        except Exception as e:
            self.print_status(f"Error inicializando Alice: {e}", "error")
            if self.debug_mode:
                import traceback
                traceback.print_exc()
            return False

    async def process_user_input(self, user_input: str):
        """Procesar input del usuario"""
        try:
            # Agregar a historial
            chat_entry = {
                "timestamp": datetime.now().isoformat(),
                "user": user_input,
                "alice": None
            }
            self.chat_history.append(chat_entry)
            
            # Procesar con NLP
            nlp_result = await self.nlp_engine.process_text(user_input)
            
            # Obtener estado emocional
            emotional_state = self.personality_manager.get_current_emotional_state()
            
            # Crear contexto
            from response_generator import ResponseContext
            context = ResponseContext(
                user_input=user_input,
                nlp_result=nlp_result,
                conversation_history=self.chat_history[-5:],  # Últimas 5 entradas
                user_emotional_state=nlp_result.get('sentiment', {}),
                alice_emotional_state=emotional_state,
                current_personality='helpful_assistant',
                memory_context=[],
                reasoning_output=None,
                system_state={'alice_state': 'idle'}
            )
            
            # Generar respuesta
            response = await self.response_generator.generate_response(context)
            
            # Actualizar historial
            self.chat_history[-1]["alice"] = response.text
            
            # Mostrar respuesta
            archetype = self.personality_manager.get_current_archetype()
            personality_name = archetype.name if archetype else "Alice"
            
            print(f"{Colors.OKGREEN}Alice ({personality_name}):{Colors.ENDC} {response.text}")
            
            # Mostrar información adicional en modo debug
            if self.debug_mode:
                print(f"{Colors.WARNING}[DEBUG] Tipo: {response.response_type.value}, Confianza: {response.confidence:.2f}{Colors.ENDC}")
                if response.emotional_tone:
                    emotions = response.emotional_tone
                    if emotions:
                        dominant_emotion = max(emotions, key=emotions.get)
                        print(f"{Colors.WARNING}[DEBUG] Emoción: {dominant_emotion} ({emotions[dominant_emotion]:.2f}){Colors.ENDC}")
            
            # Mostrar sugerencias
            if response.follow_up_suggestions:
                print(f"{Colors.OKCYAN}💡 Sugerencias:{Colors.ENDC}")
                for suggestion in response.follow_up_suggestions:
                    print(f"   • {suggestion}")
            
            return True
            
        except Exception as e:
            self.print_status(f"Error procesando input: {e}", "error")
            if self.debug_mode:
                import traceback
                traceback.print_exc()
            return False

    async def interactive_chat(self):
        """Chat interactivo"""
        self.print_status("Iniciando chat interactivo", "info")
        
        while True:
            try:
                user_input = input(f"\n{Colors.BOLD}Tú:{Colors.ENDC} ").strip()
                
                if not user_input:
                    continue
                
                # Comandos especiales
                if user_input.lower() == "exit":
                    break
                elif user_input.lower() == "debug":
                    self.debug_mode = not self.debug_mode
                    self.print_status(f"Modo debug {'activado' if self.debug_mode else 'desactivado'}", "info")
                    continue
                elif user_input.lower() == "clear":
                    self.chat_history.clear()
                    print("\033[2J\033[H")  # Limpiar pantalla
                    self.print_banner()
                    continue
                elif user_input.lower() == "stats":
                    print(f"\n{Colors.BOLD}Estadísticas:{Colors.ENDC}")
                    print(f"Mensajes en historial: {len(self.chat_history)}")
                    archetype = self.personality_manager.get_current_archetype()
                    if archetype:
                        print(f"Personalidad actual: {archetype.name}")
                    continue
                
                # Procesar con Alice
                await self.process_user_input(user_input)
                
            except KeyboardInterrupt:
                print(f"\n{Colors.WARNING}Usa 'exit' para salir{Colors.ENDC}")
            except Exception as e:
                self.print_status(f"Error en chat: {e}", "error")

    async def run(self):
        """Ejecutar launcher"""
        try:
            self.print_banner()
            
            # Inicializar Alice
            if not await self.initialize_alice():
                self.print_status("No se pudo inicializar Alice", "error")
                return False
            
            self.print_status("Alice inicializada correctamente", "success")
            
            # Iniciar chat
            await self.interactive_chat()
            
            return True
            
        except Exception as e:
            self.print_status(f"Error en launcher: {e}", "error")
            return False
        finally:
            # Cleanup
            if self.memory_manager:
                try:
                    await self.memory_manager.close()
                    self.print_status("Alice cerrada correctamente", "info")
                except:
                    pass

async def main():
    """Función principal"""
    launcher = AliceSimpleLauncher()
    
    try:
        await launcher.run()
    except KeyboardInterrupt:
        print(f"\n{Colors.WARNING}Programa interrumpido{Colors.ENDC}")
    except Exception as e:
        print(f"{Colors.FAIL}Error: {e}{Colors.ENDC}")

if __name__ == "__main__":
    asyncio.run(main())
