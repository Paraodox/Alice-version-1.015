
#!/usr/bin/env python3
"""
Alice Virtual Assistant - Punto de entrada principal
Asistente virtual anime local con capacidades avanzadas de automatización
"""

import sys
import os
import asyncio
import signal
import argparse
from pathlib import Path

# Agregar el directorio del proyecto al path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.alice_core import AliceCore
from utils.logger import setup_logger
from config.settings import load_config

class AliceApplication:
    """Aplicación principal de Alice"""
    
    def __init__(self):
        self.alice_core = None
        self.logger = None
        self.config = None
        self.running = False
    
    async def initialize(self):
        """Inicializa todos los componentes de Alice"""
        try:
            # Cargar configuración
            self.config = load_config()
            
            # Configurar logging
            self.logger = setup_logger(self.config.get('logging', {}))
            self.logger.info("=" * 50)
            self.logger.info("    ALICE - Asistente Virtual Anime Local")
            self.logger.info("    Fase 2: Núcleo Básico Implementado")
            self.logger.info("=" * 50)
            self.logger.info("Iniciando Alice Virtual Assistant...")
            
            # Inicializar el núcleo de Alice
            self.alice_core = AliceCore(self.config)
            await self.alice_core.initialize()
            
            self.logger.info("Alice inicializada correctamente")
            self.logger.info("Comandos disponibles:")
            self.logger.info("  - 'clic X Y' - Hacer clic en coordenadas")
            self.logger.info("  - 'escribir TEXTO' - Escribir texto")
            self.logger.info("  - 'abrir APLICACION' - Abrir aplicación")
            self.logger.info("  - 'captura' - Tomar captura de pantalla")
            self.logger.info("  - 'estado' - Ver estado de Alice")
            self.logger.info("  - 'ayuda' - Mostrar ayuda")
            self.logger.info("  - 'salir' - Cerrar Alice")
            return True
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error durante la inicialización: {e}")
            else:
                print(f"Error crítico durante la inicialización: {e}")
            return False
    
    async def run(self):
        """Ejecuta el bucle principal de Alice"""
        if not await self.initialize():
            return False
        
        self.running = True
        self.logger.info("Alice está lista para recibir comandos")
        
        try:
            # Configurar manejadores de señales para cierre limpio
            signal.signal(signal.SIGINT, self._signal_handler)
            signal.signal(signal.SIGTERM, self._signal_handler)
            
            # Bucle principal
            while self.running:
                await self.alice_core.process_cycle()
                await asyncio.sleep(0.1)  # Pequeña pausa para no saturar la CPU
                
        except KeyboardInterrupt:
            self.logger.info("Interrupción por teclado recibida")
        except Exception as e:
            self.logger.error(f"Error en el bucle principal: {e}")
        finally:
            await self.shutdown()
    
    async def run_command(self, command: str):
        """Ejecuta un comando específico y termina"""
        if not await self.initialize():
            return False
        
        self.logger.info(f"Ejecutando comando: {command}")
        
        try:
            result = await self.alice_core.process_command(command)
            if result:
                self.logger.info("Comando ejecutado exitosamente")
            else:
                self.logger.error("Error ejecutando comando")
            
            await self.shutdown()
            return result
            
        except Exception as e:
            self.logger.error(f"Error ejecutando comando: {e}")
            await self.shutdown()
            return False
    
    async def interactive_mode(self):
        """Modo interactivo para pruebas"""
        if not await self.initialize():
            return False
        
        self.logger.info("Modo interactivo activado. Escribe 'salir' para terminar.")
        
        try:
            while True:
                try:
                    # Leer comando del usuario
                    command = input("\nAlice> ").strip()
                    
                    if command.lower() in ['salir', 'exit', 'quit']:
                        break
                    
                    if command:
                        result = await self.alice_core.process_command(command)
                        if result:
                            print("✓ Comando ejecutado")
                        else:
                            print("✗ Error ejecutando comando")
                    
                    # Procesar ciclo de Alice
                    await self.alice_core.process_cycle()
                    
                except EOFError:
                    break
                except KeyboardInterrupt:
                    break
                    
        except Exception as e:
            self.logger.error(f"Error en modo interactivo: {e}")
        finally:
            await self.shutdown()
    
    def _signal_handler(self, signum, frame):
        """Maneja las señales del sistema para cierre limpio"""
        self.logger.info(f"Señal {signum} recibida, iniciando cierre...")
        self.running = False
    
    async def shutdown(self):
        """Cierra Alice de forma limpia"""
        self.logger.info("Cerrando Alice...")
        
        if self.alice_core:
            await self.alice_core.shutdown()
        
        self.logger.info("Alice cerrada correctamente")

def main():
    """Función principal"""
    parser = argparse.ArgumentParser(description='Alice Virtual Assistant')
    parser.add_argument('command', nargs='?', help='Comando a ejecutar')
    parser.add_argument('-i', '--interactive', action='store_true', 
                       help='Modo interactivo')
    parser.add_argument('-v', '--version', action='store_true',
                       help='Mostrar versión')
    
    args = parser.parse_args()
    
    if args.version:
        print("Alice Virtual Assistant v0.2.0")
        print("Fase 2: Núcleo Básico")
        return
    
    # Verificar versión de Python
    if sys.version_info < (3, 8):
        print("Error: Se requiere Python 3.8 o superior")
        sys.exit(1)
    
    # Crear y ejecutar la aplicación
    app = AliceApplication()
    
    try:
        if args.interactive:
            # Modo interactivo
            asyncio.run(app.interactive_mode())
        elif args.command:
            # Ejecutar comando específico
            result = asyncio.run(app.run_command(args.command))
            sys.exit(0 if result else 1)
        else:
            # Modo daemon
            asyncio.run(app.run())
    except Exception as e:
        print(f"Error fatal: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
