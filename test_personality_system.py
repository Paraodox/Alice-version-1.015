
"""
Test Personality System - Script de prueba para el sistema de personalidades múltiples
Prueba todas las funcionalidades del sistema de arquetipos
"""

import asyncio
import json
import time
from pathlib import Path

from core.personality_manager import PersonalityManager, ArchetypeType
from core.alice_core import AliceCore
from utils.logger import get_logger

class PersonalitySystemTester:
    """Tester para el sistema de personalidades múltiples"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.test_results = []
        self.config = self._get_test_config()
    
    def _get_test_config(self) -> dict:
        """Obtiene configuración de prueba"""
        return {
            "personality": {
                "learning_enabled": True,
                "adaptation_rate": 0.1,
                "max_history": 100
            },
            "nlp": {
                "language": "es",
                "confidence_threshold": 0.7
            },
            "system": {
                "max_history": 100
            },
            "voice": {"enabled": False},
            "computer": {},
            "multimedia": {},
            "games": {},
            "unity": {}
        }
    
    async def run_all_tests(self) -> bool:
        """Ejecuta todas las pruebas del sistema"""
        self.logger.info("=== INICIANDO PRUEBAS DEL SISTEMA DE PERSONALIDADES ===")
        
        tests = [
            ("Inicialización del PersonalityManager", self._test_personality_manager_init),
            ("Carga de arquetipos base", self._test_base_archetypes_loading),
            ("Cambio de arquetipos", self._test_archetype_switching),
            ("Generación de respuestas", self._test_response_generation),
            ("Sistema de aprendizaje", self._test_learning_system),
            ("Integración con AliceCore", self._test_alice_core_integration),
            ("Comandos de personalidad en NLP", self._test_nlp_personality_commands),
            ("Persistencia de datos", self._test_data_persistence),
            ("Estadísticas de personalidad", self._test_personality_stats),
            ("Manejo de errores", self._test_error_handling)
        ]
        
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            self.logger.info(f"\n--- Ejecutando: {test_name} ---")
            try:
                result = await test_func()
                if result:
                    self.logger.info(f"✅ PASÓ: {test_name}")
                    passed += 1
                else:
                    self.logger.error(f"❌ FALLÓ: {test_name}")
                
                self.test_results.append({
                    'test': test_name,
                    'passed': result,
                    'timestamp': time.time()
                })
                
            except Exception as e:
                self.logger.error(f"💥 ERROR: {test_name} - {e}")
                self.test_results.append({
                    'test': test_name,
                    'passed': False,
                    'error': str(e),
                    'timestamp': time.time()
                })
        
        # Mostrar resumen
        self._show_test_summary(passed, total)
        
        return passed == total
    
    async def _test_personality_manager_init(self) -> bool:
        """Prueba inicialización del PersonalityManager"""
        try:
            manager = PersonalityManager(self.config['personality'])
            await manager.initialize()
            
            # Verificar que se inicializó correctamente
            if not manager.initialized:
                return False
            
            # Verificar que hay arquetipos cargados
            if len(manager.personality_data) != 12:
                self.logger.error(f"Se esperaban 12 arquetipos, se encontraron {len(manager.personality_data)}")
                return False
            
            # Verificar que hay un arquetipo por defecto
            current = manager.get_current_archetype()
            if not current:
                self.logger.error("No hay arquetipo por defecto configurado")
                return False
            
            await manager.shutdown()
            return True
            
        except Exception as e:
            self.logger.error(f"Error en inicialización: {e}")
            return False
    
    async def _test_base_archetypes_loading(self) -> bool:
        """Prueba carga de arquetipos base"""
        try:
            manager = PersonalityManager(self.config['personality'])
            await manager.initialize()
            
            expected_archetypes = [
                'tsundere', 'yandere', 'kuudere', 'dandere',
                'genki_girl', 'onee_san', 'ojousama', 'imouto',
                'sensei', 'deredere', 'gyaru', 'kamidere'
            ]
            
            available = manager.get_available_archetypes()
            available_types = [arch['type'] for arch in available]
            
            for expected in expected_archetypes:
                if expected not in available_types:
                    self.logger.error(f"Arquetipo faltante: {expected}")
                    await manager.shutdown()
                    return False
            
            # Verificar que cada arquetipo tiene los datos necesarios
            for archetype in available:
                required_fields = ['name', 'type', 'description', 'signature_phrase']
                for field in required_fields:
                    if field not in archetype:
                        self.logger.error(f"Campo faltante '{field}' en arquetipo {archetype.get('name', 'unknown')}")
                        await manager.shutdown()
                        return False
            
            await manager.shutdown()
            return True
            
        except Exception as e:
            self.logger.error(f"Error cargando arquetipos: {e}")
            return False
    
    async def _test_archetype_switching(self) -> bool:
        """Prueba cambio entre arquetipos"""
        try:
            manager = PersonalityManager(self.config['personality'])
            await manager.initialize()
            
            # Probar cambio a cada arquetipo
            test_archetypes = [
                ArchetypeType.TSUNDERE,
                ArchetypeType.YANDERE,
                ArchetypeType.KUUDERE,
                ArchetypeType.DEREDERE
            ]
            
            for archetype_type in test_archetypes:
                success = await manager.set_archetype(archetype_type)
                if not success:
                    self.logger.error(f"No se pudo cambiar a {archetype_type.value}")
                    await manager.shutdown()
                    return False
                
                current = manager.get_current_archetype()
                if not current or current.type != archetype_type:
                    self.logger.error(f"Arquetipo no cambió correctamente a {archetype_type.value}")
                    await manager.shutdown()
                    return False
            
            await manager.shutdown()
            return True
            
        except Exception as e:
            self.logger.error(f"Error en cambio de arquetipos: {e}")
            return False
    
    async def _test_response_generation(self) -> bool:
        """Prueba generación de respuestas"""
        try:
            manager = PersonalityManager(self.config['personality'])
            await manager.initialize()
            
            # Probar diferentes situaciones con diferentes arquetipos
            test_cases = [
                (ArchetypeType.TSUNDERE, "saludo"),
                (ArchetypeType.YANDERE, "comando_exitoso"),
                (ArchetypeType.KUUDERE, "comando_fallido"),
                (ArchetypeType.DANDERE, "agradecimiento"),
                (ArchetypeType.GENKI_GIRL, "saludo"),
                (ArchetypeType.DEREDERE, "comando_exitoso")
            ]
            
            for archetype_type, situation in test_cases:
                await manager.set_archetype(archetype_type)
                
                response = await manager.generate_response(situation)
                
                # Verificar que la respuesta tiene los campos necesarios
                required_fields = ['text', 'expression', 'confidence', 'archetype']
                for field in required_fields:
                    if field not in response:
                        self.logger.error(f"Campo faltante '{field}' en respuesta de {archetype_type.value}")
                        await manager.shutdown()
                        return False
                
                # Verificar que el texto no está vacío
                if not response['text'] or response['text'].strip() == '':
                    self.logger.error(f"Respuesta vacía para {archetype_type.value} en situación {situation}")
                    await manager.shutdown()
                    return False
                
                # Verificar que la confianza está en rango válido
                if not (0.0 <= response['confidence'] <= 1.0):
                    self.logger.error(f"Confianza fuera de rango: {response['confidence']}")
                    await manager.shutdown()
                    return False
                
                self.logger.info(f"{archetype_type.value} - {situation}: \"{response['text']}\"")
            
            await manager.shutdown()
            return True
            
        except Exception as e:
            self.logger.error(f"Error en generación de respuestas: {e}")
            return False
    
    async def _test_learning_system(self) -> bool:
        """Prueba sistema de aprendizaje"""
        try:
            manager = PersonalityManager(self.config['personality'])
            await manager.initialize()
            
            await manager.set_archetype(ArchetypeType.DEREDERE)
            
            # Simular feedback positivo
            feedback_positive = {
                'type': 'positive',
                'intensity': 0.8,
                'command': 'test command',
                'context': {'test': True}
            }
            
            success = await manager.adapt_personality(feedback_positive)
            if not success:
                self.logger.error("No se pudo procesar feedback positivo")
                await manager.shutdown()
                return False
            
            # Simular feedback negativo
            feedback_negative = {
                'type': 'negative',
                'intensity': 0.6,
                'command': 'test command 2',
                'context': {'test': True}
            }
            
            success = await manager.adapt_personality(feedback_negative)
            if not success:
                self.logger.error("No se pudo procesar feedback negativo")
                await manager.shutdown()
                return False
            
            # Verificar que se registraron las interacciones
            if len(manager.interaction_history) == 0:
                self.logger.error("No se registraron interacciones")
                await manager.shutdown()
                return False
            
            await manager.shutdown()
            return True
            
        except Exception as e:
            self.logger.error(f"Error en sistema de aprendizaje: {e}")
            return False
    
    async def _test_alice_core_integration(self) -> bool:
        """Prueba integración con AliceCore"""
        try:
            alice = AliceCore(self.config)
            await alice.initialize()
            
            # Verificar que el personality_manager está inicializado
            if not alice.personality_manager or not alice.personality_manager.initialized:
                self.logger.error("PersonalityManager no inicializado en AliceCore")
                await alice.shutdown()
                return False
            
            # Probar métodos públicos de personalidad
            personalities = alice.get_available_personalities()
            if len(personalities) != 12:
                self.logger.error(f"Se esperaban 12 personalidades, se obtuvieron {len(personalities)}")
                await alice.shutdown()
                return False
            
            current = alice.get_current_personality()
            if not current:
                self.logger.error("No hay personalidad actual en AliceCore")
                await alice.shutdown()
                return False
            
            # Probar cambio de personalidad
            success = await alice.change_personality(ArchetypeType.TSUNDERE)
            if not success:
                self.logger.error("No se pudo cambiar personalidad desde AliceCore")
                await alice.shutdown()
                return False
            
            await alice.shutdown()
            return True
            
        except Exception as e:
            self.logger.error(f"Error en integración con AliceCore: {e}")
            return False
    
    async def _test_nlp_personality_commands(self) -> bool:
        """Prueba comandos de personalidad en NLP"""
        try:
            alice = AliceCore(self.config)
            await alice.initialize()
            
            # Probar comandos de personalidad
            test_commands = [
                "cambiar personalidad a tsundere",
                "mostrar arquetipos",
                "estadísticas de personalidad"
            ]
            
            for command in test_commands:
                result = await alice.process_command(command)
                if not result:
                    self.logger.error(f"Comando falló: {command}")
                    await alice.shutdown()
                    return False
                
                self.logger.info(f"Comando procesado exitosamente: {command}")
            
            await alice.shutdown()
            return True
            
        except Exception as e:
            self.logger.error(f"Error en comandos NLP de personalidad: {e}")
            return False
    
    async def _test_data_persistence(self) -> bool:
        """Prueba persistencia de datos"""
        try:
            # Crear manager y configurar personalidad
            manager1 = PersonalityManager(self.config['personality'])
            await manager1.initialize()
            
            await manager1.set_archetype(ArchetypeType.YANDERE)
            
            # Generar algunas interacciones
            await manager1.generate_response("saludo")
            await manager1.generate_response("comando_exitoso")
            
            await manager1.shutdown()
            
            # Crear nuevo manager y verificar que se cargó la configuración
            manager2 = PersonalityManager(self.config['personality'])
            await manager2.initialize()
            
            current = manager2.get_current_archetype()
            if not current or current.type != ArchetypeType.YANDERE:
                self.logger.error("Personalidad no se persistió correctamente")
                await manager2.shutdown()
                return False
            
            # Verificar que se cargó el historial
            if len(manager2.interaction_history) == 0:
                self.logger.error("Historial de interacciones no se persistió")
                await manager2.shutdown()
                return False
            
            await manager2.shutdown()
            return True
            
        except Exception as e:
            self.logger.error(f"Error en persistencia de datos: {e}")
            return False
    
    async def _test_personality_stats(self) -> bool:
        """Prueba estadísticas de personalidad"""
        try:
            manager = PersonalityManager(self.config['personality'])
            await manager.initialize()
            
            await manager.set_archetype(ArchetypeType.KUUDERE)
            
            stats = manager.get_personality_stats()
            
            # Verificar campos requeridos
            required_fields = [
                'current_archetype', 'traits', 'communication_style',
                'adaptation_score', 'interactions_recorded', 'learning_enabled'
            ]
            
            for field in required_fields:
                if field not in stats:
                    self.logger.error(f"Campo faltante en estadísticas: {field}")
                    await manager.shutdown()
                    return False
            
            # Verificar estructura de arquetipo actual
            current_arch = stats['current_archetype']
            arch_fields = ['name', 'type', 'description']
            for field in arch_fields:
                if field not in current_arch:
                    self.logger.error(f"Campo faltante en arquetipo actual: {field}")
                    await manager.shutdown()
                    return False
            
            # Verificar que hay rasgos
            if not stats['traits'] or len(stats['traits']) == 0:
                self.logger.error("No hay rasgos en las estadísticas")
                await manager.shutdown()
                return False
            
            await manager.shutdown()
            return True
            
        except Exception as e:
            self.logger.error(f"Error en estadísticas de personalidad: {e}")
            return False
    
    async def _test_error_handling(self) -> bool:
        """Prueba manejo de errores"""
        try:
            manager = PersonalityManager(self.config['personality'])
            await manager.initialize()
            
            # Probar arquetipo inválido
            try:
                # Esto debería fallar graciosamente
                success = await manager.set_archetype("invalid_archetype")
                if success:
                    self.logger.error("Se aceptó arquetipo inválido")
                    await manager.shutdown()
                    return False
            except Exception:
                # Se espera que falle, pero no debería crashear
                pass
            
            # Probar respuesta con situación inválida
            response = await manager.generate_response("situacion_inexistente")
            if not response or 'text' not in response:
                self.logger.error("No se manejó correctamente situación inexistente")
                await manager.shutdown()
                return False
            
            # Probar feedback inválido
            invalid_feedback = {'invalid': 'data'}
            success = await manager.adapt_personality(invalid_feedback)
            # Debería manejar graciosamente el feedback inválido
            
            await manager.shutdown()
            return True
            
        except Exception as e:
            self.logger.error(f"Error en manejo de errores: {e}")
            return False
    
    def _show_test_summary(self, passed: int, total: int):
        """Muestra resumen de pruebas"""
        self.logger.info("\n" + "="*60)
        self.logger.info("    RESUMEN DE PRUEBAS DEL SISTEMA DE PERSONALIDADES")
        self.logger.info("="*60)
        
        self.logger.info(f"Pruebas ejecutadas: {total}")
        self.logger.info(f"Pruebas pasadas: {passed}")
        self.logger.info(f"Pruebas fallidas: {total - passed}")
        self.logger.info(f"Porcentaje de éxito: {(passed/total)*100:.1f}%")
        
        if passed == total:
            self.logger.info("\n🎉 ¡TODAS LAS PRUEBAS PASARON! El sistema está funcionando correctamente.")
        else:
            self.logger.error(f"\n⚠️  {total - passed} pruebas fallaron. Revisa los logs para más detalles.")
        
        # Guardar resultados
        self._save_test_results()
    
    def _save_test_results(self):
        """Guarda resultados de pruebas"""
        try:
            results_file = Path("data/test_results.json")
            results_file.parent.mkdir(exist_ok=True)
            
            with open(results_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'timestamp': time.time(),
                    'total_tests': len(self.test_results),
                    'passed_tests': sum(1 for r in self.test_results if r['passed']),
                    'results': self.test_results
                }, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Resultados guardados en: {results_file}")
            
        except Exception as e:
            self.logger.error(f"Error guardando resultados: {e}")

async def main():
    """Función principal para ejecutar las pruebas"""
    tester = PersonalitySystemTester()
    success = await tester.run_all_tests()
    
    if success:
        print("\n✅ Todas las pruebas pasaron exitosamente!")
        return 0
    else:
        print("\n❌ Algunas pruebas fallaron. Revisa los logs.")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(asyncio.run(main()))
