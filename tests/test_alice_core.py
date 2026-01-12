
"""
Tests para Alice Core
"""

import pytest
import asyncio
from core.alice_core import AliceCore, AliceState

@pytest.fixture
def alice_config():
    return {
        'nlp': {
            'language': 'es',
            'confidence_threshold': 0.7
        },
        'computer': {
            'safe_mode': True,
            'click_delay': 0.1
        },
        'unity': {
            'host': 'localhost',
            'port': 12346  # Puerto diferente para tests
        },
        'voice': {
            'enabled': False  # Deshabilitado para tests
        },
        'learning': {
            'enabled': True
        },
        'system': {
            'max_history': 100
        }
    }

@pytest.fixture
async def alice_core(alice_config):
    core = AliceCore(alice_config)
    await core.initialize()
    return core

@pytest.mark.asyncio
async def test_alice_core_initialization(alice_config):
    """Test que Alice Core se inicializa correctamente"""
    core = AliceCore(alice_config)
    await core.initialize()
    
    assert core.initialized
    assert core.running
    assert core.state == AliceState.IDLE
    assert core.nlp_processor is not None
    assert core.computer_interface is not None

@pytest.mark.asyncio
async def test_process_command(alice_core):
    """Test procesamiento de comandos"""
    
    # Test comando válido
    result = await alice_core.process_command("estado")
    assert result is True
    assert alice_core.state == AliceState.IDLE
    
    # Test que el comando se agregó al historial
    assert len(alice_core.command_history) > 0
    assert alice_core.command_history[-1].text == "estado"

@pytest.mark.asyncio
async def test_system_commands(alice_core):
    """Test comandos del sistema"""
    
    # Test comando de estado
    result = await alice_core.process_command("estado")
    assert result is True
    
    # Test comando de ayuda
    result = await alice_core.process_command("ayuda")
    assert result is True
    
    # Test comando de versión
    result = await alice_core.process_command("version")
    assert result is True

@pytest.mark.asyncio
async def test_conversation_commands(alice_core):
    """Test comandos de conversación"""
    
    # Test saludo
    result = await alice_core.process_command("hola")
    assert result is True
    
    # Test agradecimiento
    result = await alice_core.process_command("gracias")
    assert result is True

@pytest.mark.asyncio
async def test_get_status(alice_core):
    """Test obtener estado de Alice"""
    
    status = alice_core.get_status()
    
    assert 'state' in status
    assert 'last_activity' in status
    assert 'commands_processed' in status
    assert 'active_tasks' in status
    assert 'learned_commands' in status
    assert 'initialized' in status
    assert 'running' in status
    
    assert status['state'] == AliceState.IDLE.value
    assert status['initialized'] is True
    assert status['running'] is True

@pytest.mark.asyncio
async def test_command_queue(alice_core):
    """Test cola de comandos"""
    
    # Agregar comando a la cola
    await alice_core.add_command_to_queue("estado")
    assert alice_core.command_queue.qsize() == 1
    
    # Procesar comandos pendientes
    await alice_core._process_pending_commands()
    assert alice_core.command_queue.qsize() == 0

@pytest.mark.asyncio
async def test_process_cycle(alice_core):
    """Test ciclo de procesamiento"""
    
    # Agregar algunos comandos a la cola
    await alice_core.add_command_to_queue("estado")
    await alice_core.add_command_to_queue("ayuda")
    
    # Ejecutar ciclo de procesamiento
    await alice_core.process_cycle()
    
    # Verificar que los comandos se procesaron
    assert alice_core.command_queue.qsize() == 0
    assert len(alice_core.command_history) >= 2

@pytest.mark.asyncio
async def test_learning_system(alice_core):
    """Test sistema de aprendizaje"""
    
    # Ejecutar comando exitoso
    result = await alice_core.process_command("estado")
    assert result is True
    
    # Verificar que se aprendió el comando
    if alice_core.learning_enabled:
        assert len(alice_core.learned_commands) > 0

@pytest.mark.asyncio
async def test_history_cleanup(alice_core):
    """Test limpieza de historial"""
    
    # Configurar límite bajo para test
    alice_core.max_history = 5
    
    # Agregar más comandos que el límite
    for i in range(10):
        await alice_core.process_command(f"comando {i}")
    
    # Ejecutar limpieza
    await alice_core._cleanup_history()
    
    # Verificar que el historial se limitó
    assert len(alice_core.command_history) <= alice_core.max_history

@pytest.mark.asyncio
async def test_shutdown(alice_core):
    """Test cierre limpio"""
    
    await alice_core.shutdown()
    
    assert alice_core.running is False
