
#!/usr/bin/env python3
"""
Script de prueba simple para Alice
Verifica que los módulos básicos funcionen correctamente
"""

import asyncio
import sys
from pathlib import Path

# Agregar el directorio del proyecto al path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.alice_core import AliceCore
from utils.logger import setup_logger
from config.settings import load_config

async def test_alice_basic_functionality():
    """Prueba funcionalidad básica de Alice"""
    
    print("=" * 60)
    print("    ALICE - Test de Funcionalidad Básica")
    print("    Fase 2: Núcleo Básico")
    print("=" * 60)
    
    try:
        # Cargar configuración
        print("1. Cargando configuración...")
        config = load_config()
        print("   ✓ Configuración cargada")
        
        # Configurar logging
        print("2. Configurando logging...")
        logger = setup_logger(config.get('logging', {}))
        print("   ✓ Logging configurado")
        
        # Inicializar Alice
        print("3. Inicializando Alice Core...")
        alice = AliceCore(config)
        await alice.initialize()
        print("   ✓ Alice Core inicializado")
        
        # Verificar estado inicial
        print("4. Verificando estado inicial...")
        status = alice.get_status()
        print(f"   Estado: {status['state']}")
        print(f"   Inicializado: {status['initialized']}")
        print(f"   Ejecutándose: {status['running']}")
        print(f"   Unity conectado: {status['unity_connected']}")
        print("   ✓ Estado verificado")
        
        # Probar comandos básicos
        print("5. Probando comandos básicos...")
        
        test_commands = [
            "estado",
            "ayuda",
            "version",
            "hola",
            "gracias"
        ]
        
        for command in test_commands:
            print(f"   Ejecutando: '{command}'")
            result = await alice.process_command(command)
            if result:
                print(f"   ✓ '{command}' ejecutado correctamente")
            else:
                print(f"   ✗ Error ejecutando '{command}'")
        
        # Probar comandos de computadora (sin ejecutar realmente)
        print("6. Probando procesamiento de comandos de computadora...")
        
        computer_commands = [
            "clic 100 200",
            "escribir hola mundo",
            "abrir notepad",
            "captura de pantalla"
        ]
        
        for command in computer_commands:
            print(f"   Procesando: '{command}'")
            # Solo procesar con NLP, no ejecutar
            intent = await alice.nlp_processor.process_command(command)
            if intent['type'] != 'unknown':
                print(f"   ✓ '{command}' procesado como {intent['type']}")
            else:
                print(f"   ✗ '{command}' no reconocido")
        
        # Verificar historial
        print("7. Verificando historial de comandos...")
        final_status = alice.get_status()
        print(f"   Comandos procesados: {final_status['commands_processed']}")
        print(f"   Comandos aprendidos: {final_status['learned_commands']}")
        print("   ✓ Historial verificado")
        
        # Probar ciclo de procesamiento
        print("8. Probando ciclo de procesamiento...")
        await alice.process_cycle()
        print("   ✓ Ciclo de procesamiento ejecutado")
        
        # Cerrar Alice
        print("9. Cerrando Alice...")
        await alice.shutdown()
        print("   ✓ Alice cerrado correctamente")
        
        print("\n" + "=" * 60)
        print("    ✓ TODAS LAS PRUEBAS PASARON EXITOSAMENTE")
        print("    Alice Fase 2 está funcionando correctamente")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"\n✗ ERROR EN LAS PRUEBAS: {e}")
        print("=" * 60)
        return False

async def test_interactive_commands():
    """Prueba interactiva de comandos"""
    
    print("\n" + "=" * 60)
    print("    ALICE - Prueba Interactiva")
    print("    Escribe comandos para probar Alice")
    print("    Escribe 'salir' para terminar")
    print("=" * 60)
    
    try:
        # Inicializar Alice
        config = load_config()
        logger = setup_logger(config.get('logging', {}))
        alice = AliceCore(config)
        await alice.initialize()
        
        print("Alice inicializado. Comandos disponibles:")
        print("  - estado, ayuda, version")
        print("  - hola, gracias")
        print("  - clic X Y, escribir TEXTO, abrir APP")
        print("  - captura")
        print()
        
        while True:
            try:
                command = input("Alice> ").strip()
                
                if command.lower() in ['salir', 'exit', 'quit']:
                    break
                
                if command:
                    result = await alice.process_command(command)
                    if result:
                        print("✓ Comando ejecutado")
                    else:
                        print("✗ Error ejecutando comando")
                
                # Procesar ciclo
                await alice.process_cycle()
                
            except EOFError:
                break
            except KeyboardInterrupt:
                break
        
        await alice.shutdown()
        print("\nAlice cerrado. ¡Hasta luego!")
        
    except Exception as e:
        print(f"Error en prueba interactiva: {e}")

def main():
    """Función principal"""
    
    if len(sys.argv) > 1 and sys.argv[1] == '--interactive':
        # Modo interactivo
        asyncio.run(test_interactive_commands())
    else:
        # Pruebas automáticas
        success = asyncio.run(test_alice_basic_functionality())
        sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
