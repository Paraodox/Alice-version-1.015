
"""
Personality Setup - Configuración inicial de personalidad para Alice
Permite al usuario elegir el arquetipo inicial durante la instalación
"""

import json
import asyncio
from typing import Dict, Any, Optional
from pathlib import Path

from core.personality_manager import PersonalityManager, ArchetypeType
from utils.logger import get_logger

class PersonalitySetup:
    """Configurador inicial de personalidad para Alice"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.config_file = Path("config/alice_config.json")
        self.personality_manager = None
    
    async def run_initial_setup(self) -> bool:
        """Ejecuta la configuración inicial de personalidad"""
        self.logger.info("=== CONFIGURACIÓN INICIAL DE PERSONALIDAD ALICE ===")
        
        try:
            # Cargar configuración base
            config = await self._load_base_config()
            
            # Inicializar personality manager temporalmente
            self.personality_manager = PersonalityManager(config.get('personality', {}))
            await self.personality_manager.initialize()
            
            # Mostrar bienvenida
            self._show_welcome_message()
            
            # Mostrar arquetipos disponibles
            self._show_available_archetypes()
            
            # Permitir al usuario elegir
            selected_archetype = await self._get_user_choice()
            
            if selected_archetype:
                # Configurar arquetipo seleccionado
                success = await self.personality_manager.set_archetype(selected_archetype)
                
                if success:
                    # Actualizar configuración
                    await self._update_config(selected_archetype, config)
                    
                    # Mostrar confirmación
                    await self._show_confirmation(selected_archetype)
                    
                    self.logger.info("Configuración inicial completada exitosamente")
                    return True
                else:
                    self.logger.error("Error configurando arquetipo seleccionado")
                    return False
            else:
                self.logger.info("Configuración cancelada por el usuario")
                return False
                
        except Exception as e:
            self.logger.error(f"Error en configuración inicial: {e}")
            return False
        finally:
            if self.personality_manager:
                await self.personality_manager.shutdown()
    
    async def _load_base_config(self) -> Dict[str, Any]:
        """Carga la configuración base"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                self.logger.warning("Archivo de configuración no encontrado, usando valores por defecto")
                return self._get_default_config()
        except Exception as e:
            self.logger.error(f"Error cargando configuración: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Obtiene configuración por defecto"""
        return {
            "personality": {
                "default_archetype": "deredere",
                "learning_enabled": True,
                "adaptation_rate": 0.1,
                "max_history": 1000
            }
        }
    
    def _show_welcome_message(self):
        """Muestra mensaje de bienvenida"""
        print("\n" + "="*60)
        print("    ¡BIENVENIDO A LA CONFIGURACIÓN DE ALICE!")
        print("="*60)
        print()
        print("Alice es tu asistente virtual con personalidades múltiples.")
        print("Puedes elegir entre 12 arquetipos diferentes, cada uno con")
        print("su propio estilo de comunicación y comportamiento único.")
        print()
        print("Esta configuración inicial te permitirá elegir la personalidad")
        print("que más te guste. ¡Siempre podrás cambiarla después!")
        print()
    
    def _show_available_archetypes(self):
        """Muestra los arquetipos disponibles"""
        if not self.personality_manager:
            return
        
        archetypes = self.personality_manager.get_available_archetypes()
        
        print("ARQUETIPOS DISPONIBLES:")
        print("-" * 40)
        
        for i, archetype in enumerate(archetypes, 1):
            print(f"{i:2d}. {archetype['name']}")
            print(f"    {archetype['description']}")
            print(f"    Frase característica: \"{archetype['signature_phrase']}\"")
            print()
    
    async def _get_user_choice(self) -> Optional[ArchetypeType]:
        """Obtiene la elección del usuario"""
        if not self.personality_manager:
            return None
        
        archetypes = self.personality_manager.get_available_archetypes()
        
        while True:
            try:
                print("¿Qué personalidad te gustaría que tenga Alice?")
                print("(Ingresa el número correspondiente, o 'q' para salir)")
                
                choice = input("\nTu elección: ").strip().lower()
                
                if choice == 'q':
                    return None
                
                try:
                    choice_num = int(choice)
                    if 1 <= choice_num <= len(archetypes):
                        selected_archetype = archetypes[choice_num - 1]
                        
                        # Mostrar vista previa
                        await self._show_archetype_preview(selected_archetype)
                        
                        # Confirmar elección
                        confirm = input("\n¿Confirmas esta elección? (s/n): ").strip().lower()
                        if confirm in ['s', 'si', 'sí', 'y', 'yes']:
                            return ArchetypeType(selected_archetype['type'])
                        else:
                            print("\nVolvamos a elegir...\n")
                            continue
                    else:
                        print(f"Por favor, ingresa un número entre 1 y {len(archetypes)}")
                        continue
                except ValueError:
                    print("Por favor, ingresa un número válido")
                    continue
                    
            except KeyboardInterrupt:
                print("\n\nConfiguración cancelada por el usuario")
                return None
            except Exception as e:
                self.logger.error(f"Error obteniendo elección del usuario: {e}")
                print("Error inesperado. Intenta de nuevo.")
                continue
    
    async def _show_archetype_preview(self, archetype: Dict[str, Any]):
        """Muestra una vista previa del arquetipo seleccionado"""
        print(f"\n{'='*50}")
        print(f"VISTA PREVIA: {archetype['name'].upper()}")
        print(f"{'='*50}")
        print(f"Descripción: {archetype['description']}")
        print(f"Frase característica: \"{archetype['signature_phrase']}\"")
        
        # Generar respuesta de ejemplo
        try:
            archetype_type = ArchetypeType(archetype['type'])
            await self.personality_manager.set_archetype(archetype_type)
            
            # Generar algunas respuestas de ejemplo
            examples = [
                ("saludo", "Cuando te saluda:"),
                ("comando_exitoso", "Cuando completa una tarea:"),
                ("comando_fallido", "Cuando algo sale mal:")
            ]
            
            print("\nEJEMPLOS DE RESPUESTAS:")
            for situation, description in examples:
                response = await self.personality_manager.generate_response(situation)
                print(f"  {description}")
                print(f"  → \"{response.get('text', 'Ejemplo no disponible')}\"")
                print()
                
        except Exception as e:
            self.logger.error(f"Error generando vista previa: {e}")
            print("  (Vista previa no disponible)")
    
    async def _update_config(self, archetype_type: ArchetypeType, config: Dict[str, Any]):
        """Actualiza la configuración con el arquetipo seleccionado"""
        try:
            # Actualizar configuración de personalidad
            if 'personality' not in config:
                config['personality'] = {}
            
            config['personality']['default_archetype'] = archetype_type.value
            config['personality']['initial_setup_completed'] = True
            
            # Guardar configuración actualizada
            self.config_file.parent.mkdir(exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Configuración actualizada con arquetipo: {archetype_type.value}")
            
        except Exception as e:
            self.logger.error(f"Error actualizando configuración: {e}")
            raise
    
    async def _show_confirmation(self, archetype_type: ArchetypeType):
        """Muestra confirmación de configuración completada"""
        archetype = self.personality_manager.get_current_archetype()
        
        print(f"\n{'='*60}")
        print("    ¡CONFIGURACIÓN COMPLETADA!")
        print(f"{'='*60}")
        
        if archetype:
            print(f"Alice ahora tiene la personalidad: {archetype.name}")
            print(f"Descripción: {archetype.description}")
            
            # Generar saludo final
            response = await self.personality_manager.generate_response("saludo", {
                'context': 'setup_completion'
            })
            
            print(f"\nAlice dice: \"{response.get('text', '¡Hola!')}\"")
        
        print("\nPuedes cambiar la personalidad en cualquier momento usando:")
        print("- Comando: 'cambiar personalidad a [nombre]'")
        print("- O ejecutando: python -m config.personality_settings")
        print()
        print("¡Disfruta usando Alice!")
        print("="*60)

async def main():
    """Función principal para ejecutar la configuración"""
    setup = PersonalitySetup()
    success = await setup.run_initial_setup()
    
    if success:
        print("\n¡Configuración completada exitosamente!")
        return 0
    else:
        print("\nConfiguración no completada.")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(asyncio.run(main()))
