
"""
Personality Settings - Sistema de ajustes de personalidad para Alice
Permite cambiar y configurar la personalidad después de la instalación inicial
"""

import json
import asyncio
from typing import Dict, Any, Optional, List
from pathlib import Path

from core.personality_manager import PersonalityManager, ArchetypeType
from utils.logger import get_logger

class PersonalitySettings:
    """Sistema de ajustes de personalidad para Alice"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.config_file = Path("config/alice_config.json")
        self.personality_manager = None
        self.config = {}
    
    async def run_settings_menu(self) -> bool:
        """Ejecuta el menú principal de ajustes"""
        self.logger.info("=== AJUSTES DE PERSONALIDAD ALICE ===")
        
        try:
            # Cargar configuración
            self.config = await self._load_config()
            
            # Inicializar personality manager
            self.personality_manager = PersonalityManager(self.config.get('personality', {}))
            await self.personality_manager.initialize()
            
            # Mostrar menú principal
            await self._show_main_menu()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error en ajustes de personalidad: {e}")
            return False
        finally:
            if self.personality_manager:
                await self.personality_manager.shutdown()
    
    async def _load_config(self) -> Dict[str, Any]:
        """Carga la configuración actual"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                self.logger.error("Archivo de configuración no encontrado")
                return {}
        except Exception as e:
            self.logger.error(f"Error cargando configuración: {e}")
            return {}
    
    async def _save_config(self):
        """Guarda la configuración actual"""
        try:
            self.config_file.parent.mkdir(exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            self.logger.info("Configuración guardada")
        except Exception as e:
            self.logger.error(f"Error guardando configuración: {e}")
    
    async def _show_main_menu(self):
        """Muestra el menú principal de ajustes"""
        while True:
            try:
                current_archetype = self.personality_manager.get_current_archetype()
                
                print("\n" + "="*60)
                print("    AJUSTES DE PERSONALIDAD ALICE")
                print("="*60)
                
                if current_archetype:
                    print(f"Personalidad actual: {current_archetype.name}")
                    print(f"Descripción: {current_archetype.description}")
                else:
                    print("Personalidad actual: No configurada")
                
                print("\nOPCIONES DISPONIBLES:")
                print("1. Cambiar personalidad")
                print("2. Ver todas las personalidades")
                print("3. Estadísticas de personalidad")
                print("4. Configuración avanzada")
                print("5. Probar personalidad actual")
                print("6. Restablecer a valores por defecto")
                print("0. Salir")
                
                choice = input("\nSelecciona una opción: ").strip()
                
                if choice == '0':
                    print("¡Hasta luego!")
                    break
                elif choice == '1':
                    await self._change_personality_menu()
                elif choice == '2':
                    await self._show_all_personalities()
                elif choice == '3':
                    await self._show_personality_stats()
                elif choice == '4':
                    await self._advanced_settings_menu()
                elif choice == '5':
                    await self._test_current_personality()
                elif choice == '6':
                    await self._reset_to_defaults()
                else:
                    print("Opción no válida. Intenta de nuevo.")
                    
            except KeyboardInterrupt:
                print("\n\n¡Hasta luego!")
                break
            except Exception as e:
                self.logger.error(f"Error en menú principal: {e}")
                print("Error inesperado. Intenta de nuevo.")
    
    async def _change_personality_menu(self):
        """Menú para cambiar personalidad"""
        print("\n" + "="*50)
        print("    CAMBIAR PERSONALIDAD")
        print("="*50)
        
        archetypes = self.personality_manager.get_available_archetypes()
        current_archetype = self.personality_manager.get_current_archetype()
        
        print("PERSONALIDADES DISPONIBLES:")
        print("-" * 30)
        
        for i, archetype in enumerate(archetypes, 1):
            current_marker = " (ACTUAL)" if current_archetype and archetype['type'] == current_archetype.type.value else ""
            print(f"{i:2d}. {archetype['name']}{current_marker}")
            print(f"    {archetype['description']}")
            print()
        
        while True:
            try:
                choice = input("Selecciona nueva personalidad (número) o 'b' para volver: ").strip().lower()
                
                if choice == 'b':
                    return
                
                try:
                    choice_num = int(choice)
                    if 1 <= choice_num <= len(archetypes):
                        selected_archetype = archetypes[choice_num - 1]
                        
                        # Mostrar vista previa
                        await self._show_personality_preview(selected_archetype)
                        
                        # Confirmar cambio
                        confirm = input("\n¿Cambiar a esta personalidad? (s/n): ").strip().lower()
                        if confirm in ['s', 'si', 'sí', 'y', 'yes']:
                            success = await self._apply_personality_change(selected_archetype)
                            if success:
                                print(f"\n¡Personalidad cambiada a {selected_archetype['name']}!")
                                return
                            else:
                                print("\nError cambiando personalidad. Intenta de nuevo.")
                        else:
                            continue
                    else:
                        print(f"Por favor, ingresa un número entre 1 y {len(archetypes)}")
                        continue
                except ValueError:
                    print("Por favor, ingresa un número válido")
                    continue
                    
            except Exception as e:
                self.logger.error(f"Error en cambio de personalidad: {e}")
                print("Error inesperado. Intenta de nuevo.")
    
    async def _show_personality_preview(self, archetype: Dict[str, Any]):
        """Muestra vista previa de una personalidad"""
        print(f"\n{'='*40}")
        print(f"VISTA PREVIA: {archetype['name'].upper()}")
        print(f"{'='*40}")
        print(f"Descripción: {archetype['description']}")
        print(f"Frase característica: \"{archetype['signature_phrase']}\"")
        
        # Generar respuestas de ejemplo
        try:
            archetype_type = ArchetypeType(archetype['type'])
            
            # Crear manager temporal para vista previa
            temp_manager = PersonalityManager(self.config.get('personality', {}))
            await temp_manager.initialize()
            await temp_manager.set_archetype(archetype_type)
            
            examples = [
                ("saludo", "Saludo:"),
                ("comando_exitoso", "Tarea completada:"),
                ("agradecimiento", "Cuando le agradeces:")
            ]
            
            print("\nEJEMPLOS:")
            for situation, description in examples:
                response = await temp_manager.generate_response(situation)
                print(f"  {description} \"{response.get('text', 'N/A')}\"")
            
            await temp_manager.shutdown()
            
        except Exception as e:
            self.logger.error(f"Error generando vista previa: {e}")
            print("  (Vista previa no disponible)")
    
    async def _apply_personality_change(self, archetype: Dict[str, Any]) -> bool:
        """Aplica el cambio de personalidad"""
        try:
            archetype_type = ArchetypeType(archetype['type'])
            success = await self.personality_manager.set_archetype(archetype_type)
            
            if success:
                # Actualizar configuración
                if 'personality' not in self.config:
                    self.config['personality'] = {}
                
                self.config['personality']['default_archetype'] = archetype_type.value
                await self._save_config()
                
                return True
            else:
                return False
                
        except Exception as e:
            self.logger.error(f"Error aplicando cambio de personalidad: {e}")
            return False
    
    async def _show_all_personalities(self):
        """Muestra información detallada de todas las personalidades"""
        print("\n" + "="*60)
        print("    TODAS LAS PERSONALIDADES DISPONIBLES")
        print("="*60)
        
        archetypes = self.personality_manager.get_available_archetypes()
        current_archetype = self.personality_manager.get_current_archetype()
        
        for i, archetype in enumerate(archetypes, 1):
            current_marker = " ★ ACTUAL" if current_archetype and archetype['type'] == current_archetype.type.value else ""
            
            print(f"\n{i:2d}. {archetype['name']}{current_marker}")
            print(f"    Tipo: {archetype['type']}")
            print(f"    Descripción: {archetype['description']}")
            print(f"    Frase: \"{archetype['signature_phrase']}\"")
        
        input("\nPresiona Enter para continuar...")
    
    async def _show_personality_stats(self):
        """Muestra estadísticas de personalidad"""
        print("\n" + "="*50)
        print("    ESTADÍSTICAS DE PERSONALIDAD")
        print("="*50)
        
        try:
            stats = self.personality_manager.get_personality_stats()
            
            if stats:
                current = stats.get('current_archetype', {})
                print(f"Personalidad actual: {current.get('name', 'N/A')}")
                print(f"Tipo: {current.get('type', 'N/A')}")
                print(f"Descripción: {current.get('description', 'N/A')}")
                
                print(f"\nPuntuación de adaptación: {stats.get('adaptation_score', 0.0):.2f}")
                print(f"Interacciones registradas: {stats.get('interactions_recorded', 0)}")
                print(f"Aprendizaje habilitado: {'Sí' if stats.get('learning_enabled', False) else 'No'}")
                
                # Mostrar rasgos de personalidad
                traits = stats.get('traits', [])
                if traits:
                    print("\nRASGOS DE PERSONALIDAD:")
                    for trait in traits:
                        intensity_bar = "█" * int(trait['intensity'] * 10) + "░" * (10 - int(trait['intensity'] * 10))
                        print(f"  {trait['name'].capitalize()}: [{intensity_bar}] {trait['intensity']:.1f}")
                        print(f"    {trait['description']}")
                
                # Mostrar estilo de comunicación
                comm_style = stats.get('communication_style', {})
                if comm_style:
                    print("\nESTILO DE COMUNICACIÓN:")
                    for key, value in comm_style.items():
                        if isinstance(value, (int, float)):
                            bar = "█" * int(value * 10) + "░" * (10 - int(value * 10))
                            print(f"  {key.replace('_', ' ').title()}: [{bar}] {value:.1f}")
                        else:
                            print(f"  {key.replace('_', ' ').title()}: {value}")
            else:
                print("No hay estadísticas disponibles")
                
        except Exception as e:
            self.logger.error(f"Error mostrando estadísticas: {e}")
            print("Error obteniendo estadísticas")
        
        input("\nPresiona Enter para continuar...")
    
    async def _advanced_settings_menu(self):
        """Menú de configuración avanzada"""
        while True:
            print("\n" + "="*50)
            print("    CONFIGURACIÓN AVANZADA")
            print("="*50)
            
            personality_config = self.config.get('personality', {})
            
            print("CONFIGURACIÓN ACTUAL:")
            print(f"1. Aprendizaje habilitado: {'Sí' if personality_config.get('learning_enabled', True) else 'No'}")
            print(f"2. Tasa de adaptación: {personality_config.get('adaptation_rate', 0.1):.2f}")
            print(f"3. Máximo historial: {personality_config.get('max_history', 1000)}")
            print(f"4. Adaptación automática: {'Sí' if personality_config.get('auto_adapt', True) else 'No'}")
            print(f"5. Variación de respuestas: {'Sí' if personality_config.get('response_variation', True) else 'No'}")
            print(f"6. Intensidad de expresiones: {personality_config.get('expression_intensity', 0.8):.1f}")
            print("0. Volver al menú principal")
            
            choice = input("\n¿Qué configuración quieres cambiar? ").strip()
            
            if choice == '0':
                break
            elif choice == '1':
                await self._toggle_learning()
            elif choice == '2':
                await self._change_adaptation_rate()
            elif choice == '3':
                await self._change_max_history()
            elif choice == '4':
                await self._toggle_auto_adapt()
            elif choice == '5':
                await self._toggle_response_variation()
            elif choice == '6':
                await self._change_expression_intensity()
            else:
                print("Opción no válida")
    
    async def _toggle_learning(self):
        """Activa/desactiva el aprendizaje"""
        current = self.config.get('personality', {}).get('learning_enabled', True)
        new_value = not current
        
        if 'personality' not in self.config:
            self.config['personality'] = {}
        
        self.config['personality']['learning_enabled'] = new_value
        await self._save_config()
        
        print(f"Aprendizaje {'habilitado' if new_value else 'deshabilitado'}")
    
    async def _change_adaptation_rate(self):
        """Cambia la tasa de adaptación"""
        current = self.config.get('personality', {}).get('adaptation_rate', 0.1)
        
        try:
            new_rate = float(input(f"Tasa actual: {current:.2f}. Nueva tasa (0.0-1.0): "))
            
            if 0.0 <= new_rate <= 1.0:
                if 'personality' not in self.config:
                    self.config['personality'] = {}
                
                self.config['personality']['adaptation_rate'] = new_rate
                await self._save_config()
                print(f"Tasa de adaptación cambiada a {new_rate:.2f}")
            else:
                print("Valor debe estar entre 0.0 y 1.0")
                
        except ValueError:
            print("Valor no válido")
    
    async def _change_max_history(self):
        """Cambia el máximo historial"""
        current = self.config.get('personality', {}).get('max_history', 1000)
        
        try:
            new_max = int(input(f"Máximo actual: {current}. Nuevo máximo: "))
            
            if new_max > 0:
                if 'personality' not in self.config:
                    self.config['personality'] = {}
                
                self.config['personality']['max_history'] = new_max
                await self._save_config()
                print(f"Máximo historial cambiado a {new_max}")
            else:
                print("Valor debe ser mayor a 0")
                
        except ValueError:
            print("Valor no válido")
    
    async def _toggle_auto_adapt(self):
        """Activa/desactiva adaptación automática"""
        current = self.config.get('personality', {}).get('auto_adapt', True)
        new_value = not current
        
        if 'personality' not in self.config:
            self.config['personality'] = {}
        
        self.config['personality']['auto_adapt'] = new_value
        await self._save_config()
        
        print(f"Adaptación automática {'habilitada' if new_value else 'deshabilitada'}")
    
    async def _toggle_response_variation(self):
        """Activa/desactiva variación de respuestas"""
        current = self.config.get('personality', {}).get('response_variation', True)
        new_value = not current
        
        if 'personality' not in self.config:
            self.config['personality'] = {}
        
        self.config['personality']['response_variation'] = new_value
        await self._save_config()
        
        print(f"Variación de respuestas {'habilitada' if new_value else 'deshabilitada'}")
    
    async def _change_expression_intensity(self):
        """Cambia la intensidad de expresiones"""
        current = self.config.get('personality', {}).get('expression_intensity', 0.8)
        
        try:
            new_intensity = float(input(f"Intensidad actual: {current:.1f}. Nueva intensidad (0.0-1.0): "))
            
            if 0.0 <= new_intensity <= 1.0:
                if 'personality' not in self.config:
                    self.config['personality'] = {}
                
                self.config['personality']['expression_intensity'] = new_intensity
                await self._save_config()
                print(f"Intensidad de expresiones cambiada a {new_intensity:.1f}")
            else:
                print("Valor debe estar entre 0.0 y 1.0")
                
        except ValueError:
            print("Valor no válido")
    
    async def _test_current_personality(self):
        """Prueba la personalidad actual"""
        print("\n" + "="*50)
        print("    PRUEBA DE PERSONALIDAD ACTUAL")
        print("="*50)
        
        current_archetype = self.personality_manager.get_current_archetype()
        if not current_archetype:
            print("No hay personalidad configurada")
            return
        
        print(f"Probando personalidad: {current_archetype.name}")
        print("Escribe mensajes para ver cómo responde Alice")
        print("(Escribe 'salir' para terminar la prueba)")
        
        test_situations = [
            ("saludo", "Saludo inicial"),
            ("comando_exitoso", "Tarea completada exitosamente"),
            ("comando_fallido", "Error en tarea"),
            ("agradecimiento", "Usuario agradece"),
            ("despedida", "Despedida")
        ]
        
        print("\nSITUACIONES DE PRUEBA:")
        for i, (situation, description) in enumerate(test_situations, 1):
            print(f"{i}. {description}")
        
        print("\nPuedes escribir el número de situación o tu propio mensaje:")
        
        while True:
            try:
                user_input = input("\n> ").strip()
                
                if user_input.lower() == 'salir':
                    break
                
                # Verificar si es número de situación
                try:
                    situation_num = int(user_input)
                    if 1 <= situation_num <= len(test_situations):
                        situation, description = test_situations[situation_num - 1]
                        response = await self.personality_manager.generate_response(situation)
                        print(f"Alice ({current_archetype.name}): {response.get('text', 'Sin respuesta')}")
                        print(f"Expresión: {response.get('expression', 'neutral')}")
                        continue
                except ValueError:
                    pass
                
                # Mensaje personalizado
                response = await self.personality_manager.generate_response("conversation", {
                    'user_message': user_input
                })
                print(f"Alice ({current_archetype.name}): {response.get('text', 'Sin respuesta')}")
                print(f"Expresión: {response.get('expression', 'neutral')}")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                self.logger.error(f"Error en prueba: {e}")
                print("Error en la prueba")
        
        print("\nPrueba terminada")
    
    async def _reset_to_defaults(self):
        """Restablece configuración a valores por defecto"""
        print("\n" + "="*50)
        print("    RESTABLECER A VALORES POR DEFECTO")
        print("="*50)
        
        print("ADVERTENCIA: Esto restablecerá toda la configuración de personalidad")
        print("a los valores por defecto y eliminará el historial de aprendizaje.")
        
        confirm = input("\n¿Estás seguro? (escribe 'CONFIRMAR' para continuar): ").strip()
        
        if confirm == 'CONFIRMAR':
            try:
                # Restablecer configuración
                default_personality_config = {
                    "default_archetype": "deredere",
                    "learning_enabled": True,
                    "adaptation_rate": 0.1,
                    "max_history": 1000,
                    "auto_adapt": True,
                    "response_variation": True,
                    "expression_intensity": 0.8,
                    "allow_archetype_switching": True,
                    "save_interactions": True
                }
                
                self.config['personality'] = default_personality_config
                await self._save_config()
                
                # Restablecer personalidad a Deredere
                await self.personality_manager.set_archetype(ArchetypeType.DEREDERE)
                
                # Limpiar archivos de datos
                data_files = [
                    Path("data/personality_data.json"),
                    Path("data/interaction_history.json")
                ]
                
                for file_path in data_files:
                    if file_path.exists():
                        file_path.unlink()
                
                print("\n¡Configuración restablecida a valores por defecto!")
                print("Personalidad actual: Deredere")
                
            except Exception as e:
                self.logger.error(f"Error restableciendo configuración: {e}")
                print("Error restableciendo configuración")
        else:
            print("Operación cancelada")

async def main():
    """Función principal para ejecutar los ajustes"""
    settings = PersonalitySettings()
    success = await settings.run_settings_menu()
    
    if success:
        return 0
    else:
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(asyncio.run(main()))
